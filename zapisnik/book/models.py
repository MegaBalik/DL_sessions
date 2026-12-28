from decimal import Decimal
from uuid import uuid4

from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .managers import TutorManager

ZERO = Decimal("0.00")
CENT = Decimal("0.01")


def price(label, default=None, minimum=ZERO):
    return models.DecimalField(
        label,
        max_digits=10,
        decimal_places=2,
        default=default,
        validators=[MinValueValidator(minimum)],
    )


def duration():
    return models.PositiveSmallIntegerField(
        _("Délka (min)"), default=60, validators=[MinValueValidator(5), MaxValueValidator(480)]
    )


class Tutor(AbstractUser):
    # The normalized email is the sole public login identifier.
    username = None
    email = models.EmailField(_("E-mail"), unique=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    verified = models.BooleanField(default=False)
    default_price = price(_("Cena lekce (Kč)"), 600)
    default_duration = duration()
    photo = models.BinaryField(blank=True, default=bytes)
    version = models.PositiveIntegerField(default=1)
    scope = models.UUIDField(default=uuid4, unique=True)
    objects = TutorManager()


class Attempt(models.Model):
    key = models.CharField(max_length=64, unique=True)
    count = models.PositiveIntegerField(default=0)
    started = models.DateTimeField(default=timezone.now)


class Owned(models.Model):
    owner = models.ForeignKey(Tutor, on_delete=models.CASCADE)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True


class Receipt(models.Model):
    """Deduplicate successful POSTs, even after deleting the resulting payment."""

    owner = models.ForeignKey(Tutor, on_delete=models.CASCADE)
    token = models.UUIDField()
    destination = models.TextField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["owner", "token"], name="once_per_owner")]


class Student(Owned):
    name = models.CharField(_("Jméno studenta"), max_length=120)
    email = models.EmailField(_("E-mail"), blank=True)
    phone = models.CharField(_("Telefon"), max_length=40, blank=True)
    active = models.BooleanField(_("Aktivní"), default=True)
    level = models.CharField(
        _("Úroveň"),
        max_length=2,
        blank=True,
        choices=[(x, x) for x in "A0 A1 A2 B1 B2 C1 C2".split()],
    )
    default_price = price(_("Cena lekce (Kč)"), 600)
    default_duration = duration()
    goal = models.TextField(_("Cíle a očekávání"), blank=True)
    notes = models.TextField(_("Poznámky"), blank=True)

    class Meta:
        ordering = ["name", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(default_price__gte=0, default_duration__range=(5, 480)),
                name="valid_defaults",
            )
        ]

    def __str__(self):
        return self.name


class Category(Owned):
    name = models.CharField(_("Název kategorie"), max_length=80)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["owner", "name"], name="unique_category")]

    def __str__(self):
        return self.name


class Charge(Owned):
    date = models.DateField(_("Datum"), default=timezone.localdate)
    price = price(_("Cena (Kč)"))

    class Meta:
        abstract = True
        ordering = ["-date", "-pk"]
        constraints = [
            models.CheckConstraint(condition=Q(price__gte=0), name="%(class)s_nonnegative")
        ]
        indexes = [models.Index(fields=["owner", "date"])]

    @property
    def paid(self):
        linked = self.covered if hasattr(self, "covered") else self.allocations.exists()
        return self.price if linked else ZERO

    @property
    def due(self):
        return ZERO if self.paid else self.price

    @property
    def key(self):
        return f"{self._meta.model_name}-{self.pk}"


class Lesson(Charge):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="lessons")
    start = models.TimeField(_("Začátek"), null=True, blank=True)
    duration = duration()
    content = models.TextField(_("Probírali jsme"), blank=True)
    homework = models.TextField(_("Domácí úkol"), blank=True)
    next_time = models.TextField(_("Příště"), blank=True)

    class Meta(Charge.Meta):
        ordering = ["-date", F("start").desc(nulls_last=True), "-pk"]
        constraints = Charge.Meta.constraints + [
            models.CheckConstraint(condition=Q(duration__range=(5, 480)), name="valid_minutes")
        ]

    def __str__(self):
        return _("Lekce") + f" · {self.date:%d. %m. %Y}"


class Service(Charge):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name=_("Kategorie"))
    description = models.TextField(_("Popis"), blank=True)
    student = models.ForeignKey(Student, on_delete=models.PROTECT, null=True, blank=True)
    customer = models.CharField(_("Zákazník"), max_length=120, blank=True)

    class Meta(Charge.Meta):
        constraints = Charge.Meta.constraints + [
            models.CheckConstraint(
                condition=Q(student=None) | Q(customer=""), name="single_customer"
            )
        ]

    def __str__(self):
        return f"{self.category} · {self.date:%d. %m. %Y}"


class Payment(Owned):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, null=True, blank=True)
    payer = models.CharField(_("Plátce"), max_length=160, blank=True)
    date = models.DateField(_("Datum přijetí"), default=timezone.localdate)
    amount = price(_("Přijatá částka (Kč)"), minimum=CENT)
    method = models.CharField(
        _("Způsob úhrady"),
        max_length=12,
        blank=True,
        choices=[
            ("bank", _("Bankovní převod")),
            ("cash", _("Hotově")),
            ("card", _("Kartou")),
            ("other", _("Jinak")),
        ],
    )
    notes = models.TextField(_("Poznámka"), blank=True)
    request_id = models.UUIDField(default=uuid4)

    class Meta:
        ordering = ["-date", "-pk"]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="positive_payment"),
            models.UniqueConstraint(fields=["owner", "request_id"], name="single_payment"),
        ]
        indexes = [models.Index(fields=["owner", "date"])]

    @property
    def free(self):
        used = (
            self.used
            if hasattr(self, "used")
            else self.allocations.aggregate(n=Sum(Coalesce("lesson__price", "service__price")))["n"]
        )
        return self.amount - (used or ZERO)


class Allocation(models.Model):
    payment = models.ForeignKey(Payment, related_name="allocations", on_delete=models.CASCADE)
    lesson = models.ForeignKey(
        Lesson, related_name="allocations", null=True, on_delete=models.PROTECT
    )
    service = models.ForeignKey(
        Service, related_name="allocations", null=True, on_delete=models.PROTECT
    )
    request_id = models.UUIDField(default=uuid4)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(lesson=None, service__isnull=False) | Q(service=None, lesson__isnull=False)
                ),
                name="one_target",
            ),
            models.UniqueConstraint(fields=["lesson"], name="one_payment_per_lesson"),
            models.UniqueConstraint(fields=["service"], name="one_payment_per_service"),
            models.UniqueConstraint(fields=["payment", "request_id"], name="once_per_payment"),
        ]

    @property
    def target(self):
        return self.lesson or self.service

    @property
    def amount(self):
        return self.target.price
