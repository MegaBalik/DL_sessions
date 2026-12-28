import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta
from uuid import uuid4

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Max, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from . import forms
from .ledger import charges, editor, eligible, options, payments, persist, quick, split
from .models import ZERO, Category, Lesson, Payment, Service, Student
from .navigation import origin, route


def own(request, model, pk):
    return get_object_or_404(model, owner=request.user, pk=pk)


def page(request, template, title, *, area="students", art="student", **context):
    return render(
        request,
        template + ".html",
        dict(
            title=title,
            area=area,
            art=art,
            saved=request.session.pop("saved", ""),
            today=timezone.localdate(),
            **context,
        ),
    )


def card_url(request, student, tab="card"):
    return route(request, tab, student.pk, via=None, detail=None)


def service_url(request, item):
    return route(request, "service", item.pk, detail=None)


def payment_back(request, person):
    if request.GET.get("detail", "").isdecimal() and len(request.GET["detail"]) <= 18:
        item = Service.objects.filter(
            owner=request.user, student=person, pk=request.GET["detail"]
        ).first()
        if item:
            return service_url(request, item)
    return card_url(request, person, "card" if request.GET.get("via") == "card" else "finance")


def fold(text):
    return "".join(
        c for c in unicodedata.normalize("NFD", text.casefold()) if not unicodedata.combining(c)
    )


@login_required
def students(request):
    all_students = Student.objects.filter(owner=request.user)
    inactive = request.GET.get("show") == "inactive"
    query = request.GET.get("q", "")[:120].strip()
    needle = fold(query)
    people = (
        all_students.filter(active=not inactive)
        .annotate(last=Max("lessons__date"))
        .order_by("name", "pk")
    )
    counts = Counter(s.name.casefold() for s in people)
    for s in people:
        s.duplicate = counts[s.name.casefold()] > 1
        s.matches = needle in fold(s.name)
    return page(
        request,
        "students",
        _("Studenti"),
        people=people,
        first=not all_students.exists(),
        inactive=inactive,
        query=query,
        has_matches=any(s.matches for s in people),
    )


@editor
def student_edit(request, pk=None, section=None):
    if pk:
        student = own(request, Student, pk)
        sections = {
            "personal": (forms.Personal, _("Osobní údaje")),
            "teaching": (forms.Teaching, _("Nastavení výuky")),
            "goals": (forms.Goals, _("Pedagogický profil")),
        }
        if section not in sections:
            raise Http404
        cls, title = sections[section]
        back = card_url(request, student, "profile")
    else:
        student = Student(
            owner=request.user,
            default_price=request.user.default_price,
            default_duration=request.user.default_duration,
        )
        cls, title, back = forms.NewStudent, _("Nový student"), route(request, "students")
    form = cls(request.POST or None, instance=student)
    if form.is_valid():
        persist(form.save(commit=False))
        return redirect(back if pk else card_url(request, student))
    return page(
        request,
        "edit",
        title,
        form=form,
        back=back,
        draft=True,
        subtitle=student.name if pk else None,
    )


@login_required
def student(request, pk, tab="card"):
    person = own(request, Student, pk)
    ctx = dict(student=person, tab=tab, parent=origin(request, student=person))
    art = {"profile": "student", "card": "plane", "finance": "calendar"}[tab]
    if tab == "card":
        ctx["lessons"] = list(charges(request.user).filter(student=person))
        for i, item in enumerate(ctx["lessons"]):
            item.number = len(ctx["lessons"]) - i
    if tab == "finance":
        lessons = [l for l in charges(request.user).filter(student=person) if l.due]
        services = list(charges(request.user, Service).filter(student=person))
        history = list(
            payments(request.user)
            .filter(student=person)
            .prefetch_related("allocations__lesson", "allocations__service__category")
        )
        for item in lessons + services:
            if item.due:
                item.candidates = [p for p in history if p.free >= item.price]
        ctx.update(lessons=lessons, services=services, history=history)
    return page(request, tab, person.name, art=art, **ctx)


@login_required
def services(request):
    return page(
        request,
        "services",
        _("Služby"),
        area="services",
        art="services",
        items=charges(request.user, Service),
    )


@login_required
def service(request, pk):
    item = own(request, Service, pk)
    return page(
        request,
        "service",
        item.category.name,
        area="services",
        art="services",
        item=item,
        parent=origin(request, service=item),
        allocations=item.allocations.select_related("payment"),
    )


@editor
def charge_edit(request, model, pk=None, sid=None):
    is_lesson = model == Lesson
    if pk:
        item = own(request, model, pk)
    elif is_lesson:
        s = own(request, Student, sid)
        item = Lesson(
            student=s, owner=request.user, price=s.default_price, duration=s.default_duration
        )
    else:
        item = Service(owner=request.user)
    original_student, original_price = item.student_id, item.price
    paid = item.paid if pk else ZERO
    back = (
        card_url(request, item.student)
        if is_lesson
        else service_url(request, item)
        if pk
        else reverse("services")
    )
    form = (forms.LessonForm if is_lesson else forms.ServiceForm)(
        request.POST or None, instance=item
    )
    if paid:
        form.fields["price"].disabled = True
        form.fields["price"].help_text = _("Před změnou ceny odeberte položku z rozpisu platby.")
    if form.is_valid():
        item = form.save(commit=False)
        try:
            if paid and (item.student_id != original_student or item.price != original_price):
                raise ValidationError(_("Nejdřív odeberte položku z rozpisu platby."))
            if not is_lesson and form.cleaned_data["new_category"]:
                item.category = category_for(request.user, form.cleaned_data["new_category"])
            persist(item)
            if request.POST.get("intent") == "finance":
                raise ValidationError(forms.STALE)
            if request.POST.get("paid"):
                quick(request, item)
            return redirect(
                card_url(request, item.student) + "#" + item.key
                if is_lesson
                else service_url(request, item)
            )
        except ValidationError as error:
            form.add_error(None, error)
    title = (
        (_("Upravit lekci") if pk else _("Zapsat lekci"))
        if is_lesson
        else (_("Upravit službu") if pk else _("Přidat službu"))
    )
    sources = payments(request.user).filter(student__isnull=False)
    if is_lesson:
        sources = sources.filter(student=item.student)
    return page(
        request,
        "edit",
        title,
        form=form,
        back=back,
        area="students" if is_lesson else "services",
        subtitle=item.student.name if is_lesson else "",
        draft=True,
        art="work" if is_lesson else "services",
        can_pay=not paid,
        is_service=not is_lesson,
        linked=item.student_id if is_lesson else None,
        people=Student.objects.filter(owner=request.user) if not is_lesson else [],
        sources=[p for p in sources if p.free > 0],
    )


def category_for(owner, name):
    return Category.objects.filter(
        owner=owner, name__iexact=name
    ).first() or Category.objects.create(owner=owner, name=name)


@editor
def settle(request, model, pk):
    item = own(request, model, pk)
    back = (
        card_url(request, item.student) + "#" + item.key
        if model == Lesson
        else service_url(request, item)
    )
    if not item.price:
        return redirect(back)
    if item.paid:
        return redirect(route(request, "payment", item.allocations.get().payment_id))
    error = None
    if request.method == "POST":
        try:
            if request.POST.get("revision") != str(item.version):
                raise ValidationError(forms.STALE)
            quick(request, item)
            return redirect(back)
        except ValidationError as exc:
            error = exc.messages[0]
    return page(
        request,
        "edit",
        _("Vytvořit novou platbu"),
        back=back,
        quick=item,
        can_pay=True,
        token=uuid4(),
        error=error,
        area="students" if model == Lesson else "services",
        art="calendar",
        linked=item.student_id,
        sources=eligible(request.user, item),
    )


@editor
def payment(request, pk=None, sid=None):
    if pk:
        obj = own(request, Payment, pk)
        person = obj.student
    else:
        person = own(request, Student, sid)
        obj = Payment(owner=request.user, student=person)
    service = None
    if person:
        back = payment_back(request, person)
        focus = request.GET.get("item")
        rows = options(request.user, person, obj, focus, request.POST or None)
        if focus and request.method == "GET":
            selected = next((r["item"] for r in rows if r["item"].key == focus), None)
            if not selected or (pk and obj.free < selected.price):
                return redirect(back)
            rows.sort(key=lambda row: row["item"].key != focus)
            if not pk:
                obj.amount = selected.price
    else:
        service = get_object_or_404(
            Service, owner=request.user, allocations__payment=obj, student=None
        )
        back, rows = service_url(request, service), []
    form = forms.PaymentForm(request.POST or None, instance=obj)
    if service:
        form.fields["amount"].disabled = True
    if form.is_valid():
        try:
            if service:
                persist(obj)
            else:
                split(request, obj, rows)
            return redirect(back)
        except ValidationError as exc:
            form.add_error(None, exc)
    return page(
        request,
        "edit",
        _("Upravit platbu") if pk else _("Vytvořit novou platbu"),
        area="students" if person else "services",
        art="calendar",
        form=form,
        back=back,
        subtitle=person.name if person else str(service),
        payment=obj,
        rows=rows,
        external=service,
        can_delete=bool(pk),
    )


@editor
def delete(request, model, pk):
    obj = own(request, model, pk)
    is_payment = model == Payment
    if model == Lesson:
        back = card_url(request, obj.student)
    elif model == Service:
        back = service_url(request, obj)
    elif obj.student_id:
        back = payment_back(request, obj.student)
    else:
        back = service_url(request, obj.allocations.get().service)
    blocked = not is_payment and obj.allocations.exists()
    error = None
    if request.method == "POST" and not blocked:
        if str(obj.version) != request.POST.get("revision"):
            error = forms.STALE
        else:
            dest = origin(request, service=obj)[0] if model == Service else back
            obj.delete()
            return redirect(dest)
    return page(
        request,
        "delete",
        {Payment: _("Smazat platbu"), Lesson: _("Smazat lekci"), Service: _("Smazat službu")}[
            model
        ],
        area="services" if model == Service or not obj.student_id else "students",
        art="work",
        obj=obj,
        blocked=blocked,
        back=back,
        token=uuid4(),
        error=error,
        is_payment=is_payment,
        parts=obj.allocations.all(),
    )


def summary(owner, year):
    rows = [
        dict(date=date(year, m, 1), count=0, minutes=0, teaching=ZERO, other=ZERO, cash=ZERO)
        for m in range(1, 13)
    ]
    for model, key in [(Lesson, "teaching"), (Service, "other"), (Payment, "cash")]:
        values = {"total": Sum("amount" if model == Payment else "price")}
        if model == Lesson:
            values.update(count=Count("id"), minutes=Sum("duration"))
        for part in (
            model.objects.filter(owner=owner, date__year=year)
            .values("date__month")
            .annotate(**values)
            .order_by()
        ):
            row = rows[part["date__month"] - 1]
            row[key] = part["total"]
            if model == Lesson:
                row.update(count=part["count"], minutes=part["minutes"])
    for row in rows:
        row["earned"] = row["teaching"] + row["other"]
    maximum = max(r["earned"] for r in rows) or 1
    for row in rows:
        row["height"] = round(100 * row["earned"] / maximum)
    return rows


@login_required
def reports(request, mode="month"):
    today = timezone.localdate()
    owner = request.user
    ctx = dict(mode=mode)
    if mode == "due":
        debts = defaultdict(lambda: dict(count=0, due=ZERO))
        for item in charges(owner):
            if item.due:
                d = debts[item.student]
                d["count"] += 1
                d["due"] += item.due
        ctx.update(
            debts=debts.items(),
            unassigned=[
                p
                for p in payments(owner).filter(student__isnull=False).select_related("student")
                if p.free
            ],
            items=[s for s in charges(owner, Service) if s.due],
        )
    else:
        try:
            current = date.fromisoformat(request.GET.get("m", today.strftime("%Y-%m")) + "-01")
            if not 1900 <= current.year <= 9998:
                raise ValueError
        except ValueError:
            current = today.replace(day=1)
        rows = summary(owner, current.year)
        if mode == "year":
            totals = {k: sum(r[k] for r in rows) for k in ("count", "minutes", "earned", "cash")}
            ctx.update(
                rows=rows,
                stats=totals,
                prev=date(current.year - 1, 1, 1),
                next=date(current.year + 1, 1, 1),
            )
        else:
            period = dict(owner=owner, date__month=current.month, date__year=current.year)
            ctx.update(
                stats=rows[current.month - 1],
                prev=current - timedelta(days=1),
                next=current + timedelta(days=32),
                people=Lesson.objects.filter(**period)
                .values("student_id", "student__name")
                .annotate(count=Count("pk"), total=Sum("price"))
                .order_by("student__name"),
                categories=Service.objects.filter(**period)
                .values("category__name")
                .annotate(total=Sum("price"))
                .order_by("category__name"),
            )
        ctx["current"] = current
    return page(request, "reports", _("Přehledy"), art="calendar", area="reports", **ctx)
