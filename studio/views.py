import csv
import hashlib
import io
import json
import uuid
import zipfile
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import AllocationForm, LessonForm, OtherIncomeForm, PaymentForm, ProfileForm, SignupForm, StudentForm
from .models import Activity, Allocation, IncomeCategory, Lesson, LoginThrottle, OtherIncome, Payment, Student, ZERO
from .services import activity, allocate_payment, ensure_categories, incomes_for, lessons_for, payments_for, quick_pay, remove_allocation, save_lesson, void_payment

MONTHS = ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září", "říjen", "listopad", "prosinec"]

def period(request):
    current = timezone.localdate().replace(day=1)
    try:
        raw = request.GET.get("month", current.strftime("%Y-%m"))
        current = date.fromisoformat(raw + "-01")
        if current.year < 1900 or current.year > 9998:
            raise ValueError
    except (ValueError, TypeError):
        current = timezone.localdate().replace(day=1)
    end = (current.replace(day=28) + timedelta(days=4)).replace(day=1)
    return {"period_start": current, "period_end": end, "month": current.strftime("%Y-%m"),
            "month_label": f"{MONTHS[current.month - 1]} {current.year}",
            "previous_month": (current - timedelta(days=1)).strftime("%Y-%m"), "next_month": end.strftime("%Y-%m")}

def total(queryset, field):
    return queryset.aggregate(total=Sum(field))["total"] or ZERO

def page(queryset, request, count=20):
    return Paginator(queryset, count).get_page(request.GET.get("page"))

def payment_token(request):
    return str(uuid.uuid4())

class ThrottledLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True

    def throttle_key(self):
        return hashlib.sha256((self.request.META.get("REMOTE_ADDR", "") + ":" + self.request.POST.get("username", "").lower()).encode()).hexdigest()

    def post(self, request, *args, **kwargs):
        entry = LoginThrottle.objects.filter(key=self.throttle_key()).first()
        if entry and entry.started_at > timezone.now() - timedelta(minutes=15) and entry.failures >= 8:
            form = self.get_form()
            form.is_valid()
            form.add_error(None, "Příliš mnoho pokusů. Zkuste přihlášení znovu za 15 minut.")
            return self.render_to_response(self.get_context_data(form=form), status=429)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        with transaction.atomic():
            entry, _ = LoginThrottle.objects.select_for_update().get_or_create(key=self.throttle_key())
            if entry.started_at < timezone.now() - timedelta(minutes=15):
                entry.failures = 0
                entry.started_at = timezone.now()
            entry.failures += 1
            entry.save()
        return super().form_invalid(form)

    def form_valid(self, form):
        LoginThrottle.objects.filter(key=self.throttle_key()).delete()
        return super().form_valid(form)

def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            ensure_categories(user)
        login(request, user)
        messages.success(request, "Vítejte! Přidejte prvního studenta a můžete začít.")
        return redirect("student_create")
    return render(request, "registration/signup.html", {"form": form})

@login_required
def dashboard(request):
    ctx = period(request)
    bounds = {"date__gte": ctx["period_start"], "date__lt": ctx["period_end"]}
    lessons = lessons_for(request.user)
    taught = lessons.filter(status=Lesson.Status.TAUGHT, **bounds)
    incomes = incomes_for(request.user)
    received = payments_for(request.user).filter(voided_at__isnull=True)
    unpaid = [l for l in lessons.filter(status=Lesson.Status.TAUGHT) if l.outstanding > 0]
    unpaid_other = [i for i in incomes if i.outstanding > 0]
    billed = total(taught, "price")
    other = total(incomes.filter(**bounds), "amount")
    chart = []
    anchor = ctx["period_start"]
    starts = []
    for _ in range(6):
        starts.append(anchor)
        anchor = (anchor - timedelta(days=1)).replace(day=1)
    for start in reversed(starts):
        end = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
        value = total(lessons.filter(status=Lesson.Status.TAUGHT, date__gte=start, date__lt=end), "price")
        value += total(incomes.filter(date__gte=start, date__lt=end), "amount")
        cash = total(received.filter(date__gte=start, date__lt=end), "amount")
        chart.append({"label": MONTHS[start.month - 1][:3], "value": value, "cash": cash, "selected": start == ctx["period_start"]})
    ceiling = max([max(x["value"], x["cash"]) for x in chart] + [Decimal(1)])
    for item in chart:
        item["height"] = max(2, int(item["value"] / ceiling * 100))
        item["cash_height"] = max(2, int(item["cash"] / ceiling * 100))
    ctx.update({"lesson_count": taught.count(), "minutes": total(taught, "duration"), "earned": billed + other,
        "lesson_earned": billed, "other_earned": other, "received": total(received.filter(**bounds), "amount"),
        "outstanding": sum((l.outstanding for l in unpaid), ZERO) + sum((i.outstanding for i in unpaid_other), ZERO),
        "unpaid_count": len(unpaid) + len(unpaid_other), "unpaid_lessons": unpaid[:4], "chart": chart,
        "recent_lessons": list(lessons.filter(date__lte=timezone.localdate())[:5]),
        "upcoming": list(lessons.filter(status=Lesson.Status.PLANNED, date__gte=timezone.localdate()).order_by("date", "pk")[:4]),
        "student_count": Student.objects.filter(owner=request.user, archived=False).count(),
        "activities": Activity.objects.filter(owner=request.user)[:4], "payment_token": payment_token(request)})
    return render(request, "studio/dashboard.html", ctx)

@login_required
def students(request):
    query = request.GET.get("q", "").strip()
    archived = request.GET.get("state") == "archived"
    qs = Student.objects.filter(owner=request.user, archived=archived).annotate(lesson_count=Count("lessons", filter=Q(lessons__status=Lesson.Status.TAUGHT))).order_by("name", "pk")
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(email__icontains=query) | Q(language__icontains=query))
    ctx = {"students": page(qs, request, 12), "query": query, "archived": archived,
           "active_count": Student.objects.filter(owner=request.user, archived=False).count(),
           "archived_count": Student.objects.filter(owner=request.user, archived=True).count()}
    if request.headers.get("HX-Request") == "true":
        return render(request, "studio/partials/student_grid.html", ctx)
    return render(request, "studio/students.html", ctx)

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, owner=request.user, pk=pk)
    lessons = lessons_for(request.user).filter(student=student)
    payments = payments_for(request.user).filter(student=student, voided_at__isnull=True)
    lesson_list = list(lessons)
    other = list(incomes_for(request.user).filter(student=student))
    return render(request, "studio/student_detail.html", {"student": student, "lessons": page(lesson_list, request),
        "last_lesson": next((l for l in lesson_list if l.status == "taught"), None),
        "lesson_count": sum(l.status == "taught" for l in lesson_list),
        "outstanding": sum((l.outstanding for l in lesson_list), ZERO) + sum((i.outstanding for i in other), ZERO),
        "credit": sum((p.available for p in payments), ZERO), "payments": payments[:8], "payment_token": payment_token(request)})

@login_required
@require_POST
@transaction.atomic
def student_archive(request, pk):
    student = get_object_or_404(Student.objects.select_for_update(), owner=request.user, pk=pk)
    student.archived = not student.archived
    student.version += 1
    student.save(update_fields=["archived", "version", "updated_at"])
    activity(request.user, f"{'Archivován' if student.archived else 'Obnoven'} student {student.name}.")
    messages.success(request, "Student byl archivován. Historie zůstává zachována." if student.archived else "Student je opět aktivní.")
    return redirect("student_detail", pk=pk)

@login_required
def lessons(request):
    qs = lessons_for(request.user)
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if query:
        qs = qs.filter(Q(student__name__icontains=query) | Q(content__icontains=query) | Q(homework__icontains=query))
    if status in Lesson.Status.values:
        qs = qs.filter(status=status)
    if request.GET.get("month"):
        bounds = period(request)
        qs = qs.filter(date__gte=bounds["period_start"], date__lt=bounds["period_end"])
    if request.GET.get("unpaid"):
        qs = [l for l in qs if l.outstanding > 0]
    ctx = {"lessons": page(qs, request), "query": query, "status": status, "month": request.GET.get("month", ""),
           "unpaid": bool(request.GET.get("unpaid")), "status_choices": Lesson.Status.choices,
           "payment_token": payment_token(request)}
    return render(request, "studio/lessons.html", ctx)

@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(lessons_for(request.user), pk=pk)
    return render(request, "studio/lesson_detail.html", {"lesson": lesson, "payment_token": payment_token(request),
        "allocations": lesson.allocations.select_related("payment"),
        "available_payments": [p for p in payments_for(request.user).filter(student=lesson.student, voided_at__isnull=True) if p.available > 0]})

def owned_edit(request, *, model, form_class, pk=None, title, back, initial=None):
    # The lock spans validation and saving, so revisions and financial checks cannot race.
    with transaction.atomic():
        obj = get_object_or_404(model.objects.select_for_update(), owner=request.user, pk=pk) if pk else model(owner=request.user)
        original_version = obj.version
        form = form_class(request.POST if request.method == "POST" else None, instance=obj, owner=request.user, initial=initial or {})
        if request.method == "POST" and form.is_valid():
            try:
                obj = form.save(commit=False)
                obj.version = original_version + 1 if pk else 1
                if model is Lesson:
                    obj = save_lesson(form, request.user)
                else:
                    obj.full_clean()
                    obj.save()
                activity(request.user, f"{'Upraven' if pk else 'Přidán'} záznam: {obj}.")
                messages.success(request, "Změny byly uloženy." if pk else "Záznam byl přidán.")
                response = redirect("student_detail" if model is Student else "lesson_detail" if model is Lesson else "income_detail", pk=obj.pk)
                # A one-use marker lets the client clear only the draft that was saved.
                request.session["saved_draft_path"] = request.get_full_path()
                return response
            except ValidationError as exc:
                form.add_error(None, exc)
    return render(request, "studio/edit.html", {"form": form, "title": title, "back": back,
        "kind": model.__name__.lower(), "object": obj, "is_edit": bool(pk),
        "student_defaults": list(Student.objects.filter(owner=request.user, archived=False).values("id", "default_price", "default_duration")) if model is Lesson else []})

@login_required
def student_edit(request, pk=None):
    return owned_edit(request, model=Student, form_class=StudentForm, pk=pk,
        title="Upravit studenta" if pk else "Nový student", back=reverse("student_detail", args=[pk]) if pk else reverse("students"))

@login_required
def lesson_edit(request, pk=None):
    initial = {}
    source_student = request.GET.get("student")
    if source_student:
        if not source_student.isdigit():
            raise Http404
        student = get_object_or_404(Student, pk=source_student, owner=request.user)
        initial = {"student": student.pk, "price": student.default_price, "duration": student.default_duration}
    return owned_edit(request, model=Lesson, form_class=LessonForm, pk=pk,
        title="Upravit lekci" if pk else "Nová lekce", initial=initial,
        back=reverse("lesson_detail", args=[pk]) if pk else reverse("student_detail", args=[source_student]) if source_student else reverse("lessons"))

@login_required
@require_POST
def lesson_paid(request, pk):
    get_object_or_404(Lesson, owner=request.user, pk=pk)
    try:
        token = uuid.UUID(request.POST.get("request_id", ""))
        payment = quick_pay(request.user, pk, token)
        messages.success(request, "Platba byla zaznamenána s dnešním datem. Detaily najdete v přehledu platby.")
        return redirect("payment_detail", pk=payment.pk)
    except (ValidationError, ValueError) as exc:
        messages.error(request, " ".join(exc.messages) if isinstance(exc, ValidationError) else "Neplatný formulář. Načtěte stránku znovu.")
        return redirect("lesson_detail", pk=pk)

@login_required
@require_POST
def invoice_lessons(request):
    ids = request.POST.getlist("lesson_ids")
    if any(not x.isdigit() for x in ids):
        raise Http404
    qs = Lesson.objects.filter(owner=request.user, pk__in=ids, status=Lesson.Status.TAUGHT)
    count = qs.count()
    from django.db.models import F
    qs.update(invoiced=True, version=F("version") + 1, updated_at=timezone.now())
    activity(request.user, f"Označeno jako vyfakturované: {count} lekcí.")
    messages.success(request, f"Označeno jako vyfakturované: {count} lekcí.")
    return redirect("lessons")

@login_required
def finance(request):
    ctx = period(request)
    bounds = {"date__gte": ctx["period_start"], "date__lt": ctx["period_end"]}
    all_payments = payments_for(request.user)
    month_payments = all_payments.filter(**bounds)
    credit_view = request.GET.get("view") == "credits"
    payments = [p for p in all_payments.filter(voided_at__isnull=True) if p.available > 0] if credit_view else month_payments
    incomes = incomes_for(request.user).filter(**bounds)
    ctx.update({"payments": page(payments, request), "incomes": incomes,
        "received": total(month_payments.filter(voided_at__isnull=True), "amount"),
        "other_total": total(incomes, "amount"),
        "credit": sum((p.available for p in all_payments.filter(voided_at__isnull=True)), ZERO),
        "categories": IncomeCategory.objects.filter(owner=request.user), "credit_view": credit_view,
        "unpaid_lessons": [l for l in lessons_for(request.user).filter(status=Lesson.Status.TAUGHT) if l.outstanding > 0],
        "unpaid_incomes": [i for i in incomes_for(request.user) if i.outstanding > 0]})
    return render(request, "studio/finance.html", ctx)

@login_required
def payment_create(request):
    initial = {}
    if request.GET.get("student"):
        if not request.GET["student"].isdigit():
            raise Http404
        initial["student"] = get_object_or_404(Student, owner=request.user, pk=request.GET["student"]).pk
    form = PaymentForm(request.POST if request.method == "POST" else None, owner=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            from django.contrib.auth import get_user_model
            get_user_model().objects.select_for_update().get(pk=request.user.pk)
            payment = Payment.objects.filter(owner=request.user, request_id=form.cleaned_data["submission_id"]).first()
            if not payment:
                payment = form.save(commit=False)
                payment.request_id = form.cleaned_data["submission_id"]
                payment.save()
                activity(request.user, f"Přijata platba {payment.amount} Kč od {payment.student or payment.payer}.")
        messages.success(request, "Platba je uložená. Můžete ji přiřadit k lekcím nebo ponechat jako zálohu.")
        request.session["saved_draft_path"] = request.get_full_path()
        return redirect("payment_detail", pk=payment.pk)
    return render(request, "studio/edit.html", {"form": form, "kind": "payment", "title": "Přijatá platba", "back": reverse("finance")})

@login_required
def payment_detail(request, pk):
    payment = get_object_or_404(payments_for(request.user), pk=pk)
    lessons = list(lessons_for(request.user).filter(student_id=payment.student_id, status=Lesson.Status.TAUGHT).order_by("date", "pk"))
    incomes = list(incomes_for(request.user).filter(student_id=payment.student_id).order_by("date", "pk"))
    form = AllocationForm(request.POST if request.method == "POST" else None, payment=payment, lessons=lessons, incomes=incomes)
    if request.method == "POST" and form.is_valid():
        kind, target = form.cleaned_data["target"].split(":")
        try:
            allocate_payment(request.user, pk, amount=form.cleaned_data["amount"], request_id=form.cleaned_data["submission_id"], **{f"{kind}_id": int(target)})
            messages.success(request, "Úhrada byla přiřazena.")
            return redirect("payment_detail", pk=pk)
        except (ValidationError, Lesson.DoesNotExist, OtherIncome.DoesNotExist):
            form.add_error(None, "Platba nebo položka se mezitím změnila. Načtěte aktuální stav a zkuste přiřazení znovu.")
    return render(request, "studio/payment_detail.html", {"payment": payment, "form": form,
        "allocations": payment.allocations.select_related("lesson__student", "income"), "has_targets": len(form.fields["target"].choices) > 1})

@login_required
@require_POST
def allocation_remove(request, pk):
    allocation = get_object_or_404(Allocation, payment__owner=request.user, pk=pk)
    payment_pk = allocation.payment_id
    remove_allocation(request.user, pk)
    messages.success(request, "Přiřazení bylo zrušeno. Částka zůstává na platbě k dispozici.")
    return redirect("payment_detail", pk=payment_pk)

@login_required
def payment_void(request, pk):
    payment = get_object_or_404(Payment, owner=request.user, pk=pk)
    if request.method == "POST":
        void_payment(request.user, pk)
        messages.success(request, "Platba byla stornována. Navázané lekce a služby jsou opět k úhradě.")
        return redirect("payment_detail", pk=pk)
    return render(request, "studio/confirm.html", {"title": "Stornovat platbu?", "description": f"Platba {payment.amount} Kč bude vyřazena z přijatých plateb a všechna její přiřazení se zruší. Záznam zůstane v historii.", "back": reverse("payment_detail", args=[pk]), "button": "Stornovat platbu"})

@login_required
def income_edit(request, pk=None):
    ensure_categories(request.user)
    return owned_edit(request, model=OtherIncome, form_class=OtherIncomeForm, pk=pk,
        title="Upravit další příjem" if pk else "Další příjem", back=reverse("finance"))

@login_required
def income_detail(request, pk):
    income = get_object_or_404(incomes_for(request.user), pk=pk)
    return render(request, "studio/income_detail.html", {"income": income, "allocations": income.allocations.select_related("payment")})

@login_required
@require_POST
def category_create(request):
    name = request.POST.get("name", "").strip()
    if not name or len(name) > 80:
        messages.error(request, "Název kategorie musí mít 1 až 80 znaků.")
    else:
        IncomeCategory.objects.get_or_create(owner=request.user, name=name)
        messages.success(request, "Kategorie je připravená.")
    return redirect("finance")

@login_required
def delete_record(request, kind, pk):
    model = {"lesson": Lesson, "income": OtherIncome}.get(kind)
    if model is None:
        raise Http404
    with transaction.atomic():
        obj = get_object_or_404(model.objects.select_for_update(), owner=request.user, pk=pk)
        back = reverse("lesson_detail" if kind == "lesson" else "income_detail", args=[pk])
        if request.method == "POST":
            if obj.allocations.exists():
                messages.error(request, "Nejdříve zrušte přiřazení plateb. Uhrazenou položku nelze smazat.")
                return redirect(back)
            activity(request.user, f"Smazán záznam: {obj}.")
            obj.delete()
            messages.success(request, "Záznam byl smazán.")
            return redirect("lessons" if kind == "lesson" else "finance")
    return render(request, "studio/confirm.html", {"title": "Smazat záznam?", "description": f"Záznam „{obj}“ bude trvale odstraněn. Tuto akci nelze vrátit.", "back": back, "button": "Smazat záznam"})

@login_required
def account(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profil byl uložen.")
        return redirect("account")
    return render(request, "studio/account.html", {"form": form, "activities": Activity.objects.filter(owner=request.user)[:15]})

def safe_csv(value):
    if value is None:
        return ""
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else value

@login_required
def export_data(request):
    # Full account export; labels explicitly say this is all periods.
    datasets = {}
    datasets["studenti.csv"] = (["ID", "Jméno", "E-mail", "Telefon", "Jazyk", "Úroveň", "Cena", "Délka", "Cíl", "Motivace", "Požadavky", "Zaměření", "Poznámky", "Nápady", "Web", "Tabule", "Archiv"],
        Student.objects.filter(owner=request.user).values_list("id", "name", "email", "phone", "language", "level", "default_price", "default_duration", "goal", "motivation", "requirements", "focus", "notes", "ideas", "website_url", "board_url", "archived"))
    datasets["lekce.csv"] = (["ID", "Student ID", "Student", "Číslo", "Datum", "Minuty", "Stav", "Obsah", "DÚ", "Příště", "Cena CZK", "Vyfakturováno", "Faktura"],
        Lesson.objects.filter(owner=request.user).values_list("id", "student_id", "student__name", "number", "date", "duration", "status", "content", "homework", "next_ideas", "price", "invoiced", "invoice_reference"))
    datasets["platby.csv"] = (["ID", "Student ID", "Plátce", "Datum přijetí", "Částka CZK", "Metoda", "Poznámka", "Stornováno"],
        Payment.objects.filter(owner=request.user).values_list("id", "student_id", "payer", "date", "amount", "method", "notes", "voided_at"))
    datasets["dalsi_prijmy.csv"] = (["ID", "Kategorie", "Popis", "Zákazník", "Student ID", "Datum", "Cena CZK", "Poznámky", "Vyfakturováno", "Faktura"],
        OtherIncome.objects.filter(owner=request.user).values_list("id", "category__name", "title", "customer", "student_id", "date", "amount", "notes", "invoiced", "invoice_reference"))
    datasets["prirazeni_plateb.csv"] = (["ID", "Platba ID", "Lekce ID", "Služba ID", "Částka CZK"],
        Allocation.objects.filter(payment__owner=request.user).values_list("id", "payment_id", "lesson_id", "income_id", "amount"))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for filename, (headers, rows) in datasets.items():
            buffer = io.StringIO(newline="")
            writer = csv.writer(buffer, delimiter=";")
            writer.writerow(headers)
            for row in rows:
                writer.writerow([safe_csv(value) for value in row])
            archive.writestr(filename, buffer.getvalue().encode("utf-8-sig"))
    response = HttpResponse(out.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="lektorsky-zapisnik-{timezone.localdate()}.zip"'
    return response

@login_required
def reports(request):
    try:
        year = int(request.GET.get("year", timezone.localdate().year))
        if not 1900 <= year <= 9998:
            raise ValueError
    except (ValueError, TypeError):
        year = timezone.localdate().year
    bounds = {"date__gte": date(year, 1, 1), "date__lt": date(year + 1, 1, 1)}
    lessons = list(Lesson.objects.filter(owner=request.user, status=Lesson.Status.TAUGHT, **bounds))
    incomes = list(OtherIncome.objects.filter(owner=request.user, **bounds))
    payments = list(Payment.objects.filter(owner=request.user, voided_at__isnull=True, **bounds))
    rows = []
    for month in range(1, 13):
        taught = [l for l in lessons if l.date.month == month]
        lesson_amount = sum((l.price for l in taught), ZERO)
        other_amount = sum((i.amount for i in incomes if i.date.month == month), ZERO)
        rows.append({"label": MONTHS[month - 1], "month": f"{year}-{month:02d}", "count": len(taught),
            "minutes": sum(l.duration for l in taught), "lesson_amount": lesson_amount, "other_amount": other_amount,
            "earned": lesson_amount + other_amount, "cash": sum((p.amount for p in payments if p.date.month == month), ZERO)})
    totals = {key: sum((r[key] for r in rows), ZERO) for key in ["count", "minutes", "lesson_amount", "other_amount", "earned", "cash"]}
    if request.GET.get("format") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="rocni-prehled-{year}.csv"'
        response.write("\ufeff")
        writer = csv.writer(response, delimiter=";")
        writer.writerow(["Měsíc", "Počet odučených lekcí", "Minuty", "Hodnota lekcí CZK", "Hodnota dalších služeb CZK", "Hodnota celkem CZK", "Přijaté platby CZK"])
        for row in rows:
            writer.writerow([row["month"], row["count"], row["minutes"], row["lesson_amount"], row["other_amount"], row["earned"], row["cash"]])
        writer.writerow(["CELKEM", totals["count"], totals["minutes"], totals["lesson_amount"], totals["other_amount"], totals["earned"], totals["cash"]])
        return response
    return render(request, "studio/reports.html", {"year": year, "rows": rows, "totals": totals})


def service_worker(request):
    response = FileResponse(open(settings.BASE_DIR / "static" / "sw.js", "rb"), content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    return response

def manifest(request):
    return JsonResponse({"id": "/", "name": "Digitální lektoři · Lektorský zápisník", "short_name": "Zápisník",
        "description": "Studenti, lekce a platby na jednom místě.", "lang": "cs", "start_url": "/", "scope": "/",
        "display": "standalone", "background_color": "#ffffff", "theme_color": "#0092B3",
        "icons": [{"src": "/static/brand/app-icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
                  {"src": "/static/brand/logo.png", "sizes": "500x500", "type": "image/png", "purpose": "any"}]}, content_type="application/manifest+json")
