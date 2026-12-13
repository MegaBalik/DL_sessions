from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum, Max
from django.utils import timezone
from .models import Activity, Allocation, IncomeCategory, Lesson, OtherIncome, Payment, Student, ZERO

def activity(owner, text):
    Activity.objects.create(owner=owner, text=text[:300])

def ensure_categories(owner):
    for name in ["Překlady", "Korektury", "Školení", "Kurzy", "Ostatní"]:
        IncomeCategory.objects.get_or_create(owner=owner, name=name)

def lessons_for(owner):
    return Lesson.objects.filter(owner=owner).select_related("student").annotate(paid_total=Sum("allocations__amount")).order_by("-date", "-pk")

def incomes_for(owner):
    return OtherIncome.objects.filter(owner=owner).select_related("category", "student").annotate(paid_total=Sum("allocations__amount")).order_by("-date", "-pk")

def payments_for(owner):
    return Payment.objects.filter(owner=owner).select_related("student").annotate(allocated_total=Sum("allocations__amount")).order_by("-date", "-pk")

@transaction.atomic
def save_lesson(form, owner):
    lesson = form.save(commit=False)
    # Serialize lesson numbering per student; owner is always server-derived.
    Student.objects.select_for_update().get(pk=lesson.student_id, owner=owner)
    if not lesson.pk:
        lesson.number = (Lesson.objects.filter(student=lesson.student).aggregate(n=Max("number"))["n"] or 0) + 1
    lesson.owner = owner
    lesson.full_clean()
    lesson.save()
    return lesson

@transaction.atomic
def allocate_payment(owner, payment_id, *, lesson_id=None, income_id=None, amount=None, request_id=None):
    payment = Payment.objects.select_for_update().get(pk=payment_id, owner=owner)
    if request_id:
        previous = payment.allocations.filter(request_id=request_id).first()
        if previous:
            return previous
    if bool(lesson_id) == bool(income_id):
        raise ValidationError("Vyberte právě jednu lekci nebo službu.")
    model, pk = (Lesson, lesson_id) if lesson_id else (OtherIncome, income_id)
    target = model.objects.select_for_update().get(pk=pk, owner=owner)
    if payment.voided_at:
        raise ValidationError("Zrušenou platbu nelze přiřadit.")
    if payment.student_id != target.student_id:
        raise ValidationError("Platba a položka musí patřit stejnému studentovi. U služby bez studenta použijte platbu bez studenta.")
    if isinstance(target, Lesson) and target.status != Lesson.Status.TAUGHT:
        raise ValidationError("Platbu lze přiřadit pouze k odučené lekci.")
    amount = Decimal(str(amount)) if amount is not None else min(payment.available, target.outstanding)
    if not amount.is_finite() or amount != amount.quantize(Decimal("0.01")) or amount <= ZERO:
        raise ValidationError("Částka musí být kladná, nejvýše se dvěma desetinnými místy.")
    if amount > payment.available or amount > target.outstanding:
        raise ValidationError("Částka překračuje volnou platbu nebo zbývající cenu položky.")
    extra = {"request_id": request_id} if request_id else {}
    allocation = Allocation.objects.create(payment=payment, lesson=target if lesson_id else None,
        income=target if income_id else None, amount=amount, **extra)
    activity(owner, f"Přiřazena úhrada {amount} Kč: {target}.")
    return allocation

@transaction.atomic
def remove_allocation(owner, allocation_id):
    allocation = Allocation.objects.select_related("payment").get(pk=allocation_id, payment__owner=owner)
    Payment.objects.select_for_update().get(pk=allocation.payment_id, owner=owner)
    # All financial operations lock payment first, target second.
    target = allocation.target
    type(target).objects.select_for_update().get(pk=target.pk, owner=owner)
    activity(owner, f"Zrušeno přiřazení {allocation.amount} Kč: {target}.")
    allocation.delete()

@transaction.atomic
def void_payment(owner, payment_id):
    payment = Payment.objects.select_for_update().get(pk=payment_id, owner=owner)
    if payment.voided_at:
        return
    for allocation in payment.allocations.select_related("lesson__student", "income"):
        target = allocation.target
        type(target).objects.select_for_update().get(pk=target.pk, owner=owner)
        activity(owner, f"Zrušena úhrada {allocation.amount} Kč pro {target} při stornu platby #{payment.pk}.")
    payment.allocations.all().delete()
    payment.voided_at = timezone.now()
    payment.save(update_fields=["voided_at", "updated_at"])
    activity(owner, f"Stornována platba #{payment.pk}: {payment.amount} Kč ({payment.student or payment.payer}).")

@transaction.atomic
def quick_pay(owner, lesson_id, request_id):
    # User lock orders concurrent shortcut requests before any target lock.
    from django.contrib.auth import get_user_model
    get_user_model().objects.select_for_update().get(pk=owner.pk)
    previous = Payment.objects.filter(owner=owner, request_id=request_id).first()
    if previous:
        return previous
    lesson = Lesson.objects.select_for_update().get(pk=lesson_id, owner=owner)
    if lesson.status != Lesson.Status.TAUGHT or lesson.outstanding <= ZERO:
        raise ValidationError("Tato lekce nemá částku k úhradě.")
    payment = Payment.objects.create(owner=owner, student=lesson.student, date=timezone.localdate(),
        amount=lesson.outstanding, request_id=request_id)
    allocate_payment(owner, payment.pk, lesson_id=lesson.pk, amount=payment.amount)
    activity(owner, f"Přijata platba {payment.amount} Kč od {lesson.student}.")
    return payment
