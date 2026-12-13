import csv
import io
import uuid
import zipfile
from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from .forms import LessonForm
from .models import Allocation, IncomeCategory, Lesson, OtherIncome, Payment, Student
from .services import allocate_payment, ensure_categories, quick_pay, remove_allocation, save_lesson, void_payment

class AppTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password="TestPassword2026!", first_name="Alice")
        cls.other = User.objects.create_user("bob", password="OtherPassword2026!")
        cls.student = Student.objects.create(owner=cls.user, name="Anna", default_price=600)
        cls.other_student = Student.objects.create(owner=cls.other, name="PRIVATE-BOB")
        cls.lesson = Lesson.objects.create(owner=cls.user, student=cls.student, price=600, content="Pretérito perfecto")
        cls.other_lesson = Lesson.objects.create(owner=cls.other, student=cls.other_student, price=900, content="PRIVATE-LESSON")
        ensure_categories(cls.user)
        ensure_categories(cls.other)
        cls.category = IncomeCategory.objects.filter(owner=cls.user).first()
        cls.income = OtherIncome.objects.create(owner=cls.user, category=cls.category, title="Překlad", amount=1500)

    def setUp(self):
        self.client.force_login(self.user)

    def payment(self, amount="1000", student=True):
        return Payment.objects.create(owner=self.user, student=self.student if student else None, payer="Klient", amount=Decimal(amount))

class FinanceTests(AppTestCase):
    def test_partial_and_multi_lesson_allocation(self):
        second = Lesson.objects.create(owner=self.user, student=self.student, number=2, price=700)
        payment = self.payment()
        allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="600")
        allocate_payment(self.user, payment.pk, lesson_id=second.pk, amount="400")
        self.assertEqual(self.lesson.outstanding, Decimal("0"))
        self.assertEqual(second.outstanding, Decimal("300"))
        self.assertEqual(payment.available, Decimal("0"))

    def test_multiple_payments_and_overpayment_rejected(self):
        first = self.payment("250")
        second = self.payment("500")
        allocate_payment(self.user, first.pk, lesson_id=self.lesson.pk, amount="250")
        with self.assertRaises(ValidationError):
            allocate_payment(self.user, second.pk, lesson_id=self.lesson.pk, amount="351")
        allocate_payment(self.user, second.pk, lesson_id=self.lesson.pk, amount="350")
        self.assertEqual(self.lesson.paid, Decimal("600"))
        self.assertEqual(second.available, Decimal("150"))

    def test_cannot_allocate_more_than_payment(self):
        payment = self.payment("100")
        with self.assertRaises(ValidationError):
            allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="101")
        self.assertEqual(Allocation.objects.count(), 0)

    def test_allocation_cannot_cross_accounts_or_students(self):
        payment = self.payment()
        with self.assertRaises(Lesson.DoesNotExist):
            allocate_payment(self.user, payment.pk, lesson_id=self.other_lesson.pk, amount="100")
        third = Student.objects.create(owner=self.user, name="Different student")
        lesson = Lesson.objects.create(owner=self.user, student=third, price=600)
        with self.assertRaises(ValidationError):
            allocate_payment(self.user, payment.pk, lesson_id=lesson.pk, amount="100")

    def test_cancelled_and_planned_lessons_not_payable(self):
        for status in ["planned", "cancelled"]:
            self.lesson.status = status
            self.lesson.save()
            with self.assertRaises(ValidationError):
                allocate_payment(self.user, self.payment().pk, lesson_id=self.lesson.pk, amount="100")
            self.assertEqual(self.lesson.outstanding, 0)

    def test_reversing_payment_restores_outstanding_and_preserves_history(self):
        payment = self.payment()
        allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="600")
        void_payment(self.user, payment.pk)
        payment.refresh_from_db()
        self.assertIsNotNone(payment.voided_at)
        self.assertEqual(payment.available, 0)
        self.assertEqual(self.lesson.outstanding, Decimal("600"))
        self.assertTrue(Payment.objects.filter(pk=payment.pk).exists())
        self.assertEqual(self.client.get(reverse("dashboard")).context["received"], 0)
        with self.assertRaises(ValidationError):
            allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="100")

    def test_remove_allocation_frees_credit(self):
        payment = self.payment()
        allocation = allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="600")
        remove_allocation(self.user, allocation.pk)
        self.assertEqual(payment.available, Decimal("1000"))
        self.assertEqual(self.lesson.outstanding, Decimal("600"))

    def test_non_student_income_payment(self):
        payment = self.payment("1800", student=False)
        allocate_payment(self.user, payment.pk, income_id=self.income.pk, amount="1500")
        self.assertEqual(self.income.outstanding, 0)
        self.assertEqual(payment.available, 300)

    def test_quick_payment_is_idempotent(self):
        token = uuid.uuid4()
        first = quick_pay(self.user, self.lesson.pk, token)
        second = quick_pay(self.user, self.lesson.pk, token)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Payment.objects.filter(owner=self.user).count(), 1)
        self.assertEqual(self.lesson.paid, 600)

    def test_duplicate_payment_form_is_idempotent(self):
        payload = {"student": self.student.pk, "amount": "600.00", "date": str(timezone.localdate()), "method": "bank", "submission_id": str(uuid.uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.post(reverse("payment_create"), payload).status_code, 302)
        self.assertEqual(Payment.objects.filter(owner=self.user).count(), 1)

    def test_duplicate_partial_allocation_is_idempotent(self):
        payment = self.payment()
        token = uuid.uuid4()
        first = allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="100", request_id=token)
        second = allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="100", request_id=token)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(self.lesson.paid, 100)

    def test_price_cannot_drop_below_paid_or_student_change(self):
        allocate_payment(self.user, self.payment().pk, lesson_id=self.lesson.pk, amount="500")
        self.lesson.price = Decimal("499")
        with self.assertRaises(ValidationError):
            self.lesson.full_clean()
        self.lesson.price = 600
        self.lesson.student = Student.objects.create(owner=self.user, name="New student")
        with self.assertRaises(ValidationError):
            self.lesson.full_clean()

    def test_negative_and_invalid_allocations_rejected(self):
        payment = self.payment()
        for amount in ["0", "-1", "0.001", "NaN"]:
            with self.assertRaises(ValidationError):
                allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount=amount)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Allocation.objects.create(payment=payment, amount=10)

    def test_earnings_and_cash_use_different_months(self):
        current = timezone.localdate().replace(day=1)
        previous = current - timedelta(days=1)
        self.lesson.date = previous
        self.lesson.save()
        payment = self.payment("600")
        allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount=600)
        response = self.client.get(reverse("dashboard"), {"month": previous.strftime("%Y-%m")})
        self.assertEqual(response.context["lesson_earned"], 600)
        self.assertEqual(response.context["received"], 0)
        response = self.client.get(reverse("dashboard"), {"month": current.strftime("%Y-%m")})
        self.assertEqual(response.context["lesson_earned"], 0)
        self.assertEqual(response.context["received"], 600)

    def test_aggregation_does_not_multiply_prices_for_multiple_allocations(self):
        for _ in range(3):
            allocate_payment(self.user, self.payment("200").pk, lesson_id=self.lesson.pk, amount=200)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["lesson_earned"], 600)
        self.assertEqual(response.context["received"], 600)
        self.assertEqual(response.context["lesson_count"], 1)

    def test_annual_report_and_export(self):
        payment = self.payment("250")
        allocate_payment(self.user, payment.pk, lesson_id=self.lesson.pk, amount="250")
        response = self.client.get(reverse("reports"), {"year": timezone.localdate().year})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["rows"]), 12)
        self.assertEqual(response.context["totals"]["earned"], 2100)
        self.assertEqual(response.context["totals"]["cash"], 250)
        csv_response = self.client.get(reverse("reports"), {"year": timezone.localdate().year, "format": "csv"})
        rows = list(csv.reader(io.StringIO(csv_response.content.decode("utf-8-sig")), delimiter=";"))
        self.assertEqual(len(rows), 14)
        self.assertEqual(Decimal(rows[-1][-1]), 250)
        self.assertEqual(Decimal(rows[-1][-2]), 2100)

class AccountIsolationTests(AppTestCase):
    def test_other_accounts_records_are_inaccessible(self):
        payment = Payment.objects.create(owner=self.other, student=self.other_student, amount=900)
        income = OtherIncome.objects.create(owner=self.other, category=IncomeCategory.objects.filter(owner=self.other).first(), title="PRIVATE-INCOME", amount=100)
        targets = [("student_detail", self.other_student.pk), ("student_edit", self.other_student.pk),
            ("student_archive", self.other_student.pk), ("lesson_detail", self.other_lesson.pk), ("lesson_edit", self.other_lesson.pk),
            ("lesson_paid", self.other_lesson.pk), ("payment_detail", payment.pk), ("payment_void", payment.pk),
            ("income_detail", income.pk), ("income_edit", income.pk)]
        for name, pk in targets:
            with self.subTest(name=name):
                self.assertEqual(self.client.post(reverse(name, args=[pk]), {}).status_code, 404)
        self.assertEqual(self.client.post(reverse("delete_record", args=["lesson", self.other_lesson.pk])).status_code, 404)

    def test_lists_and_exports_only_include_current_account(self):
        for route in ["dashboard", "students", "lessons", "finance"]:
            response = self.client.get(reverse(route))
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, "PRIVATE-")
        response = self.client.get(reverse("export_data"))
        archive = zipfile.ZipFile(io.BytesIO(response.content))
        self.assertEqual(len(archive.namelist()), 5)
        for name in archive.namelist():
            self.assertNotIn("PRIVATE-", archive.read(name).decode("utf-8-sig"))

    def test_form_choices_and_forged_student_owner(self):
        payload = {"student": self.other_student.pk, "price": "600", "duration": 60,
            "date": str(timezone.localdate()), "status": "taught", "owner": self.other.pk, "content": "forged"}
        response = self.client.post(reverse("lesson_create"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(Lesson.objects.filter(content="forged").exists())

    def test_bulk_invoice_only_mutates_owned_lessons(self):
        response = self.client.post(reverse("invoice_lessons"), {"lesson_ids": [self.lesson.pk, self.other_lesson.pk]})
        self.assertEqual(response.status_code, 302)
        self.lesson.refresh_from_db(); self.other_lesson.refresh_from_db()
        self.assertTrue(self.lesson.invoiced)
        self.assertFalse(self.other_lesson.invoiced)

    def test_csrf_required_for_mutations(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        response = client.post(reverse("student_archive", args=[self.student.pk]))
        self.assertEqual(response.status_code, 403)

    def test_private_responses_are_not_cacheable(self):
        response = self.client.get(reverse("student_detail", args=[self.student.pk]))
        self.assertIn("no-store", response["Cache-Control"])

    def test_anonymous_requests_redirect(self):
        self.client.logout()
        for route in ["dashboard", "students", "lessons", "finance", "export_data", "account"]:
            self.assertEqual(self.client.get(reverse(route)).status_code, 302)

class WorkflowTests(AppTestCase):
    def test_all_main_pages_render(self):
        payment = self.payment()
        for route, args in [("dashboard", []), ("students", []), ("student_detail", [self.student.pk]), ("student_create", []),
            ("student_edit", [self.student.pk]), ("lessons", []), ("lesson_create", []), ("lesson_detail", [self.lesson.pk]),
            ("lesson_edit", [self.lesson.pk]), ("finance", []), ("payment_create", []), ("payment_detail", [payment.pk]),
            ("payment_void", [payment.pk]), ("income_create", []), ("income_detail", [self.income.pk]),
            ("income_edit", [self.income.pk]), ("account", []), ("password_change", []), ("delete_record", ["lesson", self.lesson.pk])]:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(reverse(route, args=args)).status_code, 200)

    def test_stale_edit_is_rejected(self):
        self.student.version = 2
        self.student.save()
        response = self.client.post(reverse("student_edit", args=[self.student.pk]), {"name": "Overwritten", "language": "Španělština",
            "default_price": "600", "default_duration": 60, "revision": 1})
        self.assertContains(response, "mezitím změněn")
        self.student.refresh_from_db()
        self.assertEqual(self.student.name, "Anna")

    def test_lesson_numbering_and_default_price_snapshot(self):
        response = self.client.post(reverse("lesson_create"), {"student": self.student.pk, "date": str(timezone.localdate()), "duration": 60,
            "price": "650", "status": "taught", "content": "New lesson"})
        self.assertEqual(response.status_code, 302)
        lesson = Lesson.objects.get(content="New lesson")
        self.assertEqual(lesson.number, 2)
        self.student.default_price = 900
        self.student.save()
        lesson.refresh_from_db()
        self.assertEqual(lesson.price, 650)

    def test_archiving_keeps_history(self):
        self.client.post(reverse("student_archive", args=[self.student.pk]))
        self.student.refresh_from_db()
        self.assertTrue(self.student.archived)
        self.assertTrue(Lesson.objects.filter(pk=self.lesson.pk).exists())
        self.assertContains(self.client.get(reverse("students") + "?state=archived"), "Anna")

    def test_paid_record_cannot_be_deleted(self):
        allocate_payment(self.user, self.payment().pk, lesson_id=self.lesson.pk, amount=100)
        response = self.client.post(reverse("delete_record", args=["lesson", self.lesson.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Lesson.objects.filter(pk=self.lesson.pk).exists())

    def test_htmx_search_returns_fragment(self):
        response = self.client.get(reverse("students"), {"q": "Anna"}, HTTP_HX_REQUEST="true")
        self.assertContains(response, "Anna")
        self.assertNotContains(response, "<!doctype")

    def test_export_neutralizes_spreadsheet_formula_strings(self):
        self.student.name = "=HYPERLINK(\"https://example.invalid\")"
        self.student.save()
        response = self.client.get(reverse("export_data"))
        archive = zipfile.ZipFile(io.BytesIO(response.content))
        rows = list(csv.reader(io.StringIO(archive.read("studenti.csv").decode("utf-8-sig")), delimiter=";"))
        self.assertTrue(rows[1][1].startswith("'="))

    def test_future_received_payment_rejected(self):
        response = self.client.post(reverse("payment_create"), {"student": self.student.pk, "amount": "600", "method": "bank",
            "date": str(timezone.localdate()+timedelta(days=1)), "submission_id": str(uuid.uuid4())})
        self.assertContains(response, "budoucnosti")
        self.assertEqual(Payment.objects.filter(owner=self.user).count(), 0)

    def test_manifest_and_worker_are_available_without_login(self):
        self.client.logout()
        response = self.client.get(reverse("manifest"))
        self.assertEqual(response.json()["display"], "standalone")
        self.assertEqual(response.json()["lang"], "cs")
        response = self.client.get(reverse("service_worker"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Service-Worker-Allowed"], "/")
        # Consume the stream through Django's test-client wrapper. Calling close()
        # directly emits request_finished inside TestCase's PostgreSQL transaction.
        self.assertIn(b"self.addEventListener", b"".join(response.streaming_content))

    def test_signup_creates_private_empty_account(self):
        self.client.logout()
        response = self.client.post(reverse("signup"), {"first_name": "Eva", "username": "eva", "password1": "UniquePassword2026!", "password2": "UniquePassword2026!"})
        self.assertEqual(response.status_code, 302)
        eva = User.objects.get(username="eva")
        self.assertEqual(Student.objects.filter(owner=eva).count(), 0)
        self.assertEqual(IncomeCategory.objects.filter(owner=eva).count(), 5)

    def test_login_rate_limit(self):
        self.client.logout()
        for _ in range(8):
            self.client.post(reverse("login"), {"username": "alice", "password": "wrong"})
        self.assertEqual(self.client.post(reverse("login"), {"username": "alice", "password": "wrong"}).status_code, 429)
