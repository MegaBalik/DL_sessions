import re
from datetime import date, timedelta
from io import BytesIO, StringIO
from uuid import uuid4

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .accounts import initialize
from .models import Allocation, Category, Lesson, Payment, Service, Student, Tutor
from .views import summary


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class Journal(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.owner = Tutor.objects.create_user("test@example.com", "password-1234", verified=True)
        initialize(self.owner)
        self.s = Student.objects.create(owner=self.owner, name="Jana")
        self.cat = Category.objects.get(owner=self.owner, name="Storno")
        self.client.force_login(self.owner)

    def post(self, url, revision=0, **kwargs):
        return self.client.post(url, dict({"token": uuid4(), "revision": revision}, **kwargs))

    def lesson(self, **kwargs):
        data = dict(price=600, duration=60, date=self.today)
        res = self.post(reverse("lesson_new", args=[self.s.pk]), **dict(data, **kwargs))
        self.assertEqual(
            res.status_code, 302, getattr(res, "context", None) and res.context["form"].errors
        )
        return Lesson.objects.latest("pk")

    def test_create_and_profile(self):
        res = self.post("/student/novy/", name="José", default_price=650, default_duration=45)
        s = Student.objects.get(name="José")
        self.assertRedirects(res, f"/student/{s.pk}/")
        self.post(
            f"/student/{s.pk}/profil/teaching/",
            1,
            level="A2",
            default_price=500,
            default_duration=75,
        )
        s.refresh_from_db()
        self.assertEqual(s.default_price, 500)
        self.assertEqual(
            self.client.get(f"/student/{s.pk}/lekce/").context["form"]["duration"].value(), 75
        )
        self.assertContains(self.client.get("/?q=JOSÉ"), "José")

    def test_new_student_settings(self):
        self.post("/ucet/", 1, first_name="Eva", default_duration=90, default_price=810)
        form = self.client.get("/student/novy/").context["form"]
        self.assertEqual(form["default_price"].value(), 810)
        self.s.refresh_from_db()
        self.assertEqual(self.s.default_price, 600)

    def test_numbering(self):
        latest = self.lesson()
        self.lesson(date=self.today - timedelta(1))
        self.lesson(start="08:30")
        res = self.client.get(f"/student/{self.s.pk}/")
        self.assertEqual([x.number for x in res.context["lessons"]], [3, 2, 1])
        self.assertEqual(res.context["lessons"][1].pk, latest.pk)

    def test_stale_edit_and_invalid_data(self):
        item = self.lesson()
        url = f"/lekce/{item.pk}/"
        values = dict(price=600, date=self.today, duration=60)
        self.post(url, 1, content="Nový", **values)
        self.assertContains(self.post(url, 1, content="Starý", **values), "mezi")
        item.refresh_from_db()
        self.assertEqual(item.content, "Nový")
        for bad in [dict(duration=500), dict(date=self.today + timedelta(days=1)), dict(price=-1)]:
            self.assertEqual(self.post(url, 2, **dict(values, **bad)).status_code, 200)

    def test_free_and_duplicate(self):
        token = uuid4()
        self.lesson(price=0, token=token)
        self.lesson(price=0, token=token)
        self.assertEqual(Lesson.objects.count(), 1)
        self.assertFalse(Payment.objects.exists())

    def test_quick(self):
        l = self.lesson(paid="on")
        self.assertEqual(l.due, 0)
        self.assertEqual(Payment.objects.get().method, "")
        self.assertRedirects(
            self.client.get(f"/lekce/{l.pk}/uhrada/"), f"/platba/{Payment.objects.get().pk}/"
        )
        self.assertEqual(self.post(f"/lekce/{l.pk}/smazat/", 1).status_code, 200)
        self.assertTrue(Lesson.objects.exists())

    def test_quick_existing_payment(self):
        p = Payment.objects.create(owner=self.owner, student=self.s, amount=1000)
        l = self.lesson()
        url = f"/lekce/{l.pk}/uhrada/"
        self.assertContains(self.client.get(url), 'data-cost="600.00"')
        self.assertEqual(self.post(url, 1).status_code, 200)
        self.post(url, 1, source=p.pk)
        self.assertEqual(p.free, 400)
        self.assertEqual(l.due, 0)
        self.assertEqual(Payment.objects.count(), 1)
        url = f"/student/{self.s.pk}/lekce/"
        res = self.post(url, price=600, date=self.today, duration=60, paid="on", source=p.pk)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Lesson.objects.count(), 1)

    def test_split_over_year(self):
        l1 = self.lesson(date="2025-01-03")
        l2 = self.lesson(date="2025-01-05")
        data = {"amount": 1400, "date": "2024-12-29", "pick": [l1.key, l2.key]}
        self.post(f"/student/{self.s.pk}/platba/", **data)
        p = Payment.objects.get()
        self.assertEqual(p.free, 200)
        self.assertEqual(l2.due, 0)
        self.assertEqual(summary(self.owner, 2024)[11]["cash"], 1400)
        self.assertEqual(summary(self.owner, 2025)[0]["cash"], 0)
        self.assertEqual(summary(self.owner, 2025)[0]["earned"], 1200)
        data["pick"] = [l1.key]
        self.post(f"/platba/{p.pk}/", 1, **data)
        self.assertEqual(p.free, 800)
        self.assertEqual(l2.due, 600)
        self.post(f"/platba/{p.pk}/smazat/", 2)
        self.assertFalse(Payment.objects.exists())
        self.assertEqual(l1.due, 600)

    def test_no_partial_payment_or_merging(self):
        item = self.lesson()
        url = f"/student/{self.s.pk}/platba/"
        for n in (400, 200):
            self.assertEqual(
                self.post(url, date=self.today, amount=n, pick=item.key).status_code, 200
            )
            self.post(url, date=self.today, amount=n)
        self.assertEqual(Payment.objects.count(), 2)
        for p in Payment.objects.all():
            self.assertEqual(
                self.post(f"/lekce/{item.pk}/uhrada/", 1, source=p.pk).status_code, 200
            )
        self.assertEqual(item.due, 600)
        self.assertFalse(Allocation.objects.exists())
        self.assertEqual(self.client.get(f"/lekce/{item.pk}/uhrada/").context["sources"], [])
        self.post(f"/lekce/{item.pk}/uhrada/", 1)
        self.assertEqual(Payment.objects.count(), 3)
        self.assertEqual(item.due, 0)

    def test_fixed_price_and_one_payment(self):
        item = self.lesson()
        url = f"/student/{self.s.pk}/platba/"
        self.post(url, date=self.today, amount=800, pick=item.key, **{"part-" + item.key: 100})
        self.assertFalse(Payment.objects.exists())
        self.post(url, date=self.today, amount=800, pick=item.key)
        self.assertEqual(Payment.objects.get().free, 200)
        self.post(url, date=self.today, amount=800, pick=item.key)
        self.assertEqual(Payment.objects.count(), 1)
        self.assertEqual(item.allocations.get().amount, 600)
        p = Payment.objects.get()
        self.post(f"/platba/{p.pk}/", 1, amount=500, date=self.today, pick=item.key)
        p.refresh_from_db()
        self.assertEqual(p.amount, 800)
        self.assertEqual(item.due, 0)

    def test_prefill_and_origin(self):
        item = self.lesson()
        url = f"/student/{self.s.pk}/platba/?origin=due&item={item.key}"
        response = self.client.get(url)
        self.assertEqual(response.context["form"]["amount"].value(), 600)
        self.assertTrue(response.context["rows"][0]["checked"])
        self.assertNotContains(response, 'name="part-')
        result = self.post(url, amount=600, date=self.today, pick=item.key)
        self.assertRedirects(result, f"/student/{self.s.pk}/finance/?origin=due")
        finance = self.client.get(result.url)
        self.assertContains(finance, 'href="/prehledy/nezaplaceno/#student-')
        self.assertContains(finance, "Rozpis platby")
        self.assertNotContains(finance, "Nepřiřazeno")
        self.assertNotContains(finance, "<small>—")
        self.assertContains(finance, f"/student/{self.s.pk}/profil/?origin=due")

    def test_month_origin_and_query(self):
        self.s.name = "Věra Nováková"
        self.s.save()
        self.assertTrue(self.client.get("/?q=NOVA").context["has_matches"])
        self.assertFalse(self.client.get("/?q=xy").context["has_matches"])
        url = f"/student/{self.s.pk}/profil/?origin=month&m=2025-01"
        self.assertContains(
            self.client.get(url), 'href="/prehledy/?m=2025-01&amp;expanded=1#student-'
        )
        self.assertNotContains(
            self.client.get(url.split("?")[0] + "?origin=https://example.com/"),
            'href="https://example.com/',
        )

    def test_service_payment_selection(self):
        self.post(
            "/sluzby/nova/",
            student=self.s.pk,
            customer=self.s.name,
            date=self.today,
            price=300,
            category=self.cat.pk,
        )
        service = Service.objects.get()
        small = Payment.objects.create(owner=self.owner, student=self.s, amount=200)
        big = Payment.objects.create(owner=self.owner, student=self.s, amount=500)
        response = self.client.get(f"/student/{self.s.pk}/finance/?origin=due")
        self.assertEqual(response.context["services"][0].candidates, [big])
        self.assertContains(response, f"/sluzby/{service.pk}/?origin=due&amp;via=finance")
        self.assertEqual(
            self.client.get(f"/platba/{small.pk}/?item={service.key}").status_code, 302
        )
        self.post(f"/platba/{big.pk}/", 1, date=self.today, amount=500, pick=service.key)
        self.assertEqual(service.due, 0)
        self.assertEqual(big.free, 200)
        self.assertContains(self.client.get(f"/student/{self.s.pk}/finance/"), "Zbývá přiřadit")
        self.assertContains(self.client.get(f"/sluzby/{service.pk}/?origin=due"), "← Nezaplaceno")

    def test_mixed_and_transaction(self):
        l = self.lesson()
        self.post(
            "/sluzby/nova/",
            student=self.s.pk,
            customer=self.s.name,
            date=self.today,
            price=300,
            category=self.cat.pk,
        )
        s = Service.objects.get()
        data = {
            "amount": 899,
            "date": self.today,
            "pick": [l.key, s.key],
        }
        url = f"/student/{self.s.pk}/platba/"
        self.assertEqual(self.post(url, **data).status_code, 200)
        self.assertFalse(Payment.objects.exists())
        data.update(amount=900, token=uuid4())
        self.post(url, **data)
        self.post(url, **data)
        self.assertEqual(Payment.objects.count(), 1)
        self.assertEqual(s.due + l.due, 0)
        self.assertEqual(summary(self.owner, self.today.year)[self.today.month - 1]["count"], 1)

    def test_finance_handoff_never_creates_receipt_for_unlinked_service(self):
        result = self.post(
            "/sluzby/nova/",
            price=350,
            date=self.today,
            category=self.cat.pk,
            intent="finance",
            paid="on",
            customer="Externí klient",
        )
        self.assertEqual(result.status_code, 200)
        self.assertFalse(Payment.objects.exists())
        self.assertFalse(Service.objects.exists())

    def test_external(self):
        self.post(
            "/sluzby/nova/",
            customer=self.s.name,
            price=900,
            date="2025-12-20",
            new_category="Konference",
            paid="on",
            received="2025-12-22",
        )
        s = Service.objects.get()
        self.assertIsNone(s.student)
        p = Payment.objects.get()
        self.assertEqual(p.free, 0)
        self.assertEqual(p.date, date(2025, 12, 22))
        self.post(f"/platba/{p.pk}/", 1, date=self.today, amount=800, method="cash")
        p.refresh_from_db()
        self.assertEqual(p.amount, 900)
        self.assertEqual(p.method, "cash")
        self.post(f"/platba/{p.pk}/smazat/", 2)
        self.assertEqual(s.due, 900)
        self.assertFalse(Payment.objects.exists())

    def test_inactive_and_reports(self):
        self.lesson()
        self.post(f"/student/{self.s.pk}/profil/personal/", 1, name="Jana")
        self.assertNotContains(self.client.get("/"), "Jana")
        self.assertContains(self.client.get("/?show=inactive"), "Jana")
        self.assertContains(self.client.get("/prehledy/nezaplaceno/"), "Jana")

    def test_separation(self):
        other = Tutor.objects.create_user("other@example.com", "xx")
        l = self.lesson(paid="on")
        p = Payment.objects.get()
        self.client.force_login(other)
        for url in [
            f"/student/{self.s.pk}/",
            f"/lekce/{l.pk}/",
            f"/platba/{p.pk}/",
            f"/student/{self.s.pk}/finance/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.post(f"/platba/{p.pk}/smazat/", 1).status_code, 404)
        self.assertTrue(Payment.objects.exists())

    def test_sign_up_and_reset(self):
        self.client.logout()
        password = "Tucan-43215!"
        res = self.client.post(
            "/registrace/", dict(email="user@example.com", password1=password, password2=password)
        )
        self.assertRedirects(res, "/overeni/")
        code = re.search(r"\d{6}", mail.outbox[-1].body).group()
        self.assertFalse(Tutor.objects.filter(email="user@example.com").exists())
        self.assertRedirects(self.client.post("/overeni/", dict(code=code)), "/")
        self.assertContains(self.client.get("/"), "Vítejte")
        self.client.post("/odhlaseni/")
        self.client.post("/obnova/", dict(email="user@example.com"))
        link = re.search(r"http://testserver(/\S+)", mail.outbox[-1].body).group(1)
        url = self.client.get(link).url
        self.assertRedirects(
            self.client.post(
                url, dict(new_password1="Other-Test123", new_password2="Other-Test123")
            ),
            "/obnoveno/",
        )
        self.assertTrue(self.client.login(email="user@example.com", password="Other-Test123"))

    def test_existing_payment_replay_and_stale_assignment(self):
        p = Payment.objects.create(owner=self.owner, student=self.s, amount=800)
        l1, l2 = self.lesson(), self.lesson()
        key = uuid4()
        for attempt in range(2):
            self.post(f"/lekce/{l1.pk}/uhrada/", 1, source=p.pk, token=key)
        self.assertEqual(p.free, 200)
        self.assertEqual(Allocation.objects.count(), 1)
        self.assertEqual(self.post(f"/lekce/{l2.pk}/uhrada/", 1, source=p.pk).status_code, 200)
        resp = self.post(f"/platba/{p.pk}/", 1, date=self.today, amount=200)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(l1.due, 0)
        self.assertEqual(l2.due, 600)
        self.assertEqual(p.free, 200)

    def test_assignment_cross_student(self):
        other = Student.objects.create(owner=self.owner, name="Jiný student")
        l = self.lesson()
        self.post(
            f"/student/{other.pk}/platba/",
            date=self.today,
            amount=600,
            pick=l.key,
        )
        self.assertFalse(Payment.objects.exists())
        self.assertEqual(l.due, 600)

    def test_backdated_quick_and_no_future(self):
        self.lesson(date="2025-01-05", paid="on", received="2024-12-30")
        self.assertEqual(Payment.objects.get().date, date(2024, 12, 30))
        result = self.post(
            f"/student/{self.s.pk}/lekce/",
            price=800,
            date="2025-03-01",
            duration=60,
            paid="on",
            received=self.today + timedelta(days=1),
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(Lesson.objects.count(), 1)
        self.assertEqual(Payment.objects.count(), 1)

    def test_wrong_code_expiry(self):
        url = "/ucet/zrusit/"
        self.client.post(url, dict(step="password", password="password-1234"))
        code = re.search(r"\d{6}", mail.outbox[-1].body).group()
        session = self.client.session
        session["close"]["until"] = 1
        session.save()
        self.client.post(url, dict(step="code", code=code))
        self.assertNotIn("close", self.client.session)
        self.assertTrue(Tutor.objects.exists())

    def test_login_limit(self):
        self.client.logout()
        for attempt in range(9):
            r = self.client.post("/prihlaseni/", dict(username=self.owner.email, password="bad"))
        self.assertEqual(r.status_code, 429)

    def test_change_category_preserves_service(self):
        self.post("/sluzby/nova/", price=1200, category=self.cat.pk, date=self.today)
        self.post(f"/ucet/kategorie/{self.cat.pk}/", 1, name="Náhrada")
        self.assertEqual(Service.objects.get().category.name, "Náhrada")
        self.assertEqual(Category.objects.count(), 6)

    def test_picture(self):
        buf = BytesIO()
        Image.new("RGB", (20, 30)).save(buf, "PNG")
        self.post(
            "/ucet/",
            1,
            default_price=600,
            default_duration=60,
            picture=SimpleUploadedFile("test.png", buf.getvalue(), content_type="image/png"),
        )
        self.assertEqual(self.client.get("/ucet/fotka/")["Content-Type"], "image/jpeg")
        self.assertEqual(Client().get("/ucet/fotka/").status_code, 302)
        self.post("/ucet/", 2, default_price=600, default_duration=60, remove=True)
        self.assertEqual(self.client.get("/ucet/fotka/").status_code, 404)

    def test_delete_account(self):
        other = Tutor.objects.create_user("other@example.com", "xx")
        self.lesson(paid="on")
        second = Client()
        second.force_login(self.owner)
        url = "/ucet/zrusit/"
        self.client.post(url, dict(step="password", password="password-1234"))
        code = re.search(r"\d{6}", mail.outbox[-1].body).group()
        self.client.post(url, dict(step="code", code="invalid"))
        self.assertNotIn("confirmed", self.client.session["close"])
        self.client.post(url, dict(step="code", code=code))
        key = self.client.session["close"]["confirmed"]
        self.client.post(url, dict(step="cancel"))
        self.client.post(url, dict(step="delete", confirmation=key))
        self.assertTrue(Lesson.objects.exists())
        self.client.post(url, dict(step="password", password="password-1234"))
        code = re.search(r"\d{6}", mail.outbox[-1].body).group()
        self.client.post(url, dict(step="code", code=code))
        self.client.post(
            url, dict(step="delete", confirmation=self.client.session["close"]["confirmed"])
        )
        self.assertEqual(second.get("/").status_code, 302)
        self.assertEqual(Tutor.objects.get(), other)
        self.assertFalse(Allocation.objects.exists())
        self.assertFalse(Student.objects.exists())

    @override_settings(DEBUG=True)
    def test_seed_whole_payments(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from django.core.management import call_command

        from .ledger import payments

        with TemporaryDirectory() as temporary, self.settings(BASE_DIR=Path(temporary)):
            call_command("create_demo", stdout=StringIO())
            demo = Tutor.objects.get(email="demo@example.com")
            self.assertEqual(Student.objects.filter(owner=demo).count(), 10)
            self.assertEqual(Lesson.objects.filter(owner=demo).count(), 182)
            self.assertTrue(all(p.free >= 0 for p in payments(demo)))
            self.assertTrue(any(0 < p.free < p.amount for p in payments(demo)))
            self.assertTrue(Allocation.objects.filter(payment__owner=demo).exists())
            self.assertEqual(
                Lesson.objects.filter(
                    owner=demo, student__name="Jana Nováková", allocations=None
                ).count(),
                2,
            )
