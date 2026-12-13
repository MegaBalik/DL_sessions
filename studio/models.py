import uuid
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q, Sum
from django.utils import timezone

ZERO = Decimal("0.00")

class OwnedModel(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True

class Student(OwnedModel):
    name = models.CharField("Jméno studenta", max_length=120)
    email = models.EmailField("E-mail", blank=True)
    phone = models.CharField("Telefon", max_length=40, blank=True)
    language = models.CharField("Jazyk", max_length=60, default="Španělština")
    level = models.CharField("Úroveň", max_length=20, blank=True, choices=[(x, x) for x in ["A0", "A1", "A2", "B1", "B2", "C1", "C2"]])
    default_price = models.DecimalField("Obvyklá cena lekce (Kč)", max_digits=10, decimal_places=2, default=600, validators=[MinValueValidator(0)])
    default_duration = models.PositiveSmallIntegerField("Délka lekce (min)", default=60, validators=[MinValueValidator(5), MaxValueValidator(480)])
    goal = models.TextField("Náš cíl", blank=True)
    requirements = models.TextField("Požadavky studenta", blank=True)
    motivation = models.TextField("Motivace", blank=True)
    focus = models.TextField("Na co se zaměřit", blank=True)
    notes = models.TextField("Poznámky", blank=True)
    ideas = models.TextField("Nápady na příští hodiny", blank=True)
    website_url = models.URLField("Odkaz na materiály / web", blank=True)
    board_url = models.URLField("Odkaz na společnou tabuli", blank=True)
    archived = models.BooleanField(default=False)

    class Meta:
        ordering = ["name", "pk"]
        constraints = [models.CheckConstraint(condition=Q(default_price__gte=0), name="student_price_nonnegative")]
        indexes = [models.Index(fields=["owner", "archived"])]

    def __str__(self):
        return self.name

    @property
    def initials(self):
        return "".join(p[0] for p in self.name.split()[:2]).upper()

    @property
    def color(self):
        return ["blue", "pink", "gold", "green"][self.pk % 4]

class Lesson(OwnedModel):
    class Status(models.TextChoices):
        TAUGHT = "taught", "Odučená"
        PLANNED = "planned", "Plánovaná"
        CANCELLED = "cancelled", "Zrušená"

    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="lessons", verbose_name="Student")
    number = models.PositiveIntegerField(default=1)
    date = models.DateField("Datum lekce", default=timezone.localdate)
    duration = models.PositiveSmallIntegerField("Délka (min)", default=60, validators=[MinValueValidator(5), MaxValueValidator(480)])
    status = models.CharField("Stav", max_length=12, choices=Status.choices, default=Status.TAUGHT)
    content = models.TextField("Probíraný obsah", blank=True)
    homework = models.TextField("Domácí úkol", blank=True)
    next_ideas = models.TextField("Příště navázat na", blank=True)
    price = models.DecimalField("Cena lekce (Kč)", max_digits=10, decimal_places=2, default=600, validators=[MinValueValidator(0)])
    invoiced = models.BooleanField("Vyfakturováno", default=False)
    invoice_reference = models.CharField("Číslo / reference faktury", max_length=100, blank=True)

    class Meta:
        ordering = ["-date", "-pk"]
        constraints = [models.UniqueConstraint(fields=["student", "number"], name="unique_student_lesson_number"),
                       models.CheckConstraint(condition=Q(price__gte=0), name="lesson_price_nonnegative")]
        indexes = [models.Index(fields=["owner", "date"])]

    def __str__(self):
        return f"{self.student.name} · lekce {self.number}"

    @property
    def paid(self):
        if hasattr(self, "paid_total"):
            return self.paid_total or ZERO
        return self.allocations.aggregate(total=Sum("amount"))["total"] or ZERO

    @property
    def outstanding(self):
        return max(ZERO, self.price - self.paid) if self.status == self.Status.TAUGHT else ZERO

    def clean(self):
        super().clean()
        if self.date and self.status == self.Status.TAUGHT and self.date > timezone.localdate():
            raise ValidationError("Budoucí lekci označte jako plánovanou.")
        if self.student_id and self.owner_id and self.student.owner_id != self.owner_id:
            raise ValidationError("Student nepatří k vašemu účtu.")
        if self.pk and self.paid:
            original = Lesson.objects.get(pk=self.pk)
            if original.student_id != self.student_id:
                raise ValidationError("U lekce s platbou nelze změnit studenta.")
            if self.status != self.Status.TAUGHT or self.price < self.paid:
                raise ValidationError("Nejdříve zrušte přiřazení plateb. Cena nesmí být nižší než uhrazená částka.")

class IncomeCategory(OwnedModel):
    name = models.CharField("Název kategorie", max_length=80)
    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["owner", "name"], name="unique_owner_category")]
    def __str__(self):
        return self.name

class OtherIncome(OwnedModel):
    category = models.ForeignKey(IncomeCategory, on_delete=models.PROTECT, verbose_name="Kategorie")
    title = models.CharField("Popis služby", max_length=180)
    customer = models.CharField("Zákazník", max_length=120, blank=True)
    student = models.ForeignKey(Student, null=True, blank=True, on_delete=models.PROTECT, related_name="other_incomes", verbose_name="Student (volitelné)")
    date = models.DateField("Datum služby", default=timezone.localdate)
    amount = models.DecimalField("Cena (Kč)", max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    notes = models.TextField("Poznámky", blank=True)
    invoiced = models.BooleanField("Vyfakturováno", default=False)
    invoice_reference = models.CharField("Číslo / reference faktury", max_length=100, blank=True)

    class Meta:
        ordering = ["-date", "-pk"]
        constraints = [models.CheckConstraint(condition=Q(amount__gte=0), name="income_nonnegative")]
        indexes = [models.Index(fields=["owner", "date"])]

    def __str__(self):
        return self.title

    @property
    def paid(self):
        if hasattr(self, "paid_total"):
            return self.paid_total or ZERO
        return self.allocations.aggregate(total=Sum("amount"))["total"] or ZERO

    @property
    def outstanding(self):
        return max(ZERO, self.amount - self.paid)

    def clean(self):
        if self.category_id and self.owner_id and self.category.owner_id != self.owner_id:
            raise ValidationError("Kategorie nepatří k vašemu účtu.")
        if self.student_id and self.owner_id and self.student.owner_id != self.owner_id:
            raise ValidationError("Student nepatří k vašemu účtu.")
        if self.pk and self.paid:
            original = OtherIncome.objects.get(pk=self.pk)
            if self.student_id != original.student_id or self.amount < self.paid:
                raise ValidationError("U uhrazené služby nelze změnit studenta ani snížit cenu pod uhrazenou částku.")

class Payment(OwnedModel):
    student = models.ForeignKey(Student, null=True, blank=True, on_delete=models.PROTECT, related_name="payments", verbose_name="Student (volitelné)")
    payer = models.CharField("Plátce / popis platby", max_length=160, blank=True)
    date = models.DateField("Datum přijetí platby", default=timezone.localdate)
    amount = models.DecimalField("Přijatá částka (Kč)", max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    method = models.CharField("Způsob úhrady", max_length=20, default="bank", choices=[("bank", "Bankovní převod"), ("cash", "Hotově"), ("card", "Kartou"), ("other", "Jinak")])
    notes = models.TextField("Poznámka", blank=True)
    request_id = models.UUIDField(default=uuid.uuid4, editable=False)
    voided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-date", "-pk"]
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="payment_positive"),
                       models.UniqueConstraint(fields=["owner", "request_id"], name="unique_payment_request")]
        indexes = [models.Index(fields=["owner", "date"])]

    def __str__(self):
        return f"{self.student or self.payer} · {self.amount} Kč"

    @property
    def allocated(self):
        if hasattr(self, "allocated_total"):
            return self.allocated_total or ZERO
        return self.allocations.aggregate(total=Sum("amount"))["total"] or ZERO

    @property
    def available(self):
        return ZERO if self.voided_at else self.amount - self.allocated

    def clean(self):
        if self.student_id and self.owner_id and self.student.owner_id != self.owner_id:
            raise ValidationError("Student nepatří k vašemu účtu.")
        if not self.student_id and not self.payer.strip():
            raise ValidationError("Vyberte studenta nebo vyplňte plátce.")
        if self.date > timezone.localdate():
            raise ValidationError("Přijatá platba nemůže mít datum v budoucnosti.")

class Allocation(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name="allocations")
    lesson = models.ForeignKey(Lesson, null=True, blank=True, on_delete=models.PROTECT, related_name="allocations")
    income = models.ForeignKey(OtherIncome, null=True, blank=True, on_delete=models.PROTECT, related_name="allocations")
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    request_id = models.UUIDField(default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=(Q(lesson__isnull=False, income__isnull=True) | Q(lesson__isnull=True, income__isnull=False)), name="allocation_one_target"),
                       models.CheckConstraint(condition=Q(amount__gt=0), name="allocation_positive"),
                       models.UniqueConstraint(fields=["payment", "request_id"], name="unique_allocation_request")]

    @property
    def target(self):
        return self.lesson or self.income

class Activity(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at", "-pk"]

class LoginThrottle(models.Model):
    key = models.CharField(max_length=64, unique=True)
    failures = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
