"""All changes are serialized by the tutor row (SQLite uses BEGIN IMMEDIATE)."""

from functools import wraps
from uuid import UUID, uuid5

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods

from .forms import STALE
from .models import ZERO, Allocation, Lesson, Payment, Receipt, Service, Tutor


def editor(view):
    @wraps(view)
    @login_required
    @require_http_methods(["GET", "POST"])
    def locked(request, *args, **kwargs):
        if request.method != "POST":
            return view(request, *args, **kwargs)
        try:
            token = UUID(request.POST.get("token", ""))
        except ValueError:
            return render(request, "error.html", {"error": STALE}, status=400)
        with transaction.atomic():
            owner = get_object_or_404(Tutor.objects.select_for_update(), pk=request.user.pk)
            request.user = owner
            previous = Receipt.objects.filter(owner=owner, token=token).first()
            if previous:
                return redirect(previous.destination)
            request.token = token
            response = view(request, *args, **kwargs)
            if response.status_code == 302:
                Receipt.objects.create(owner=owner, token=token, destination=response.url)
                request.session["saved"] = request.path
            else:
                transaction.set_rollback(True)
            return response

    return locked


def persist(obj):
    if obj.pk:
        obj.version += 1
    obj.save()
    return obj


def charges(owner, model=Lesson):
    qs = (
        model.objects.filter(owner=owner)
        .select_related("student")
        .annotate(covered=Count("allocations"))
        .order_by(*model._meta.ordering)
    )
    return qs.select_related("category") if model == Service else qs


def payments(owner):
    return (
        Payment.objects.filter(owner=owner)
        .annotate(used=Sum(Coalesce("allocations__lesson__price", "allocations__service__price")))
        .order_by("-date", "-pk")
    )


def eligible(owner, item):
    if not item.student_id or not item.price:
        return []
    return [p for p in payments(owner).filter(student_id=item.student_id) if p.free >= item.price]


def assign(payment, target, token):
    if payment.owner_id != target.owner_id or payment.student_id != target.student_id:
        raise ValidationError(_("Platba a položka musí patřit stejnému studentovi."))
    if not payment.student_id and (
        not isinstance(target, Service) or target.price != payment.amount
    ):
        raise ValidationError(_("Platba musí odpovídat ceně služby."))
    # Read the current balance under the tutor lock, never a cached annotation.
    used = (
        payment.allocations.aggregate(n=Sum(Coalesce("lesson__price", "service__price")))["n"]
        or ZERO
    )
    if not target.price or target.allocations.exists() or target.price > payment.amount - used:
        raise ValidationError(_("Tuto položku nelze k platbě přiřadit. Zkontrolujte rozpis."))
    Allocation.objects.create(
        payment=payment,
        request_id=uuid5(token, target.key),
        **{target._meta.model_name: target},
    )


def quick(request, item):
    if not item.price or item.paid:
        raise ValidationError(_("Položka je již zaplacená nebo zdarma."))
    sources = eligible(request.user, item)
    source = request.POST.get("source", "")
    if sources and not source:
        raise ValidationError(_("Vyberte platbu."))
    if source and source != "new":
        payment = next((p for p in sources if str(p.pk) == source), None)
        if not payment or payment.free < item.price:
            raise ValidationError(_("Vybraná platba není pro tuto položku dostupná."))
        persist(payment)
    else:
        today = timezone.localdate()
        received = forms.DateField().clean(request.POST.get("received") or today)
        if received > today or (item.date == today and received != today):
            raise ValidationError(_("Zkontrolujte datum přijetí platby."))
        payment = Payment.objects.create(
            owner=request.user,
            student=item.student,
            date=received,
            amount=item.price,
            request_id=request.token,
            payer="" if item.student_id else item.customer or str(item),
        )
    assign(payment, item, request.token)


def options(owner, student, payment, focus, post):
    current = set()
    if payment.pk:
        current = {a.target.key for a in payment.allocations.select_related("lesson", "service")}
    selected = set(post.getlist("pick")) if post is not None else current | {focus}
    rows = []
    for model in (Lesson, Service):
        for item in charges(owner, model).filter(student=student).reverse():
            if item.due or item.key in current:
                rows.append(dict(item=item, checked=item.key in selected))
    return rows


def split(request, payment, rows):
    selected = request.POST.getlist("pick")
    items = [row["item"] for row in rows if row["checked"]]
    if len(selected) != len(items) or any(k.startswith("part-") for k in request.POST):
        raise ValidationError(STALE)
    if sum(item.price for item in items) > payment.amount:
        raise ValidationError(_("Součet vybraných položek překračuje částku platby."))
    if not payment.pk:
        payment.request_id = request.token
    persist(payment)
    current = {a.target.key: a for a in payment.allocations.select_related("lesson", "service")}
    for key, link in current.items():
        if key not in selected:
            link.delete()
    for item in items:
        if item.key not in current:
            assign(payment, item, request.token)
