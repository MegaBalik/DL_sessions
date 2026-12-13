import uuid
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q
from .models import IncomeCategory, Lesson, OtherIncome, Payment, Student

class StyledFormMixin:
    def style_fields(self):
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "checkbox"
            elif not isinstance(field.widget, forms.HiddenInput):
                field.widget.attrs["class"] = "input"
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs["rows"] = 3
            if isinstance(field, forms.DecimalField):
                field.widget.attrs.update({"step": "0.01", "inputmode": "decimal"})
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "input"})
                field.input_formats = ["%Y-%m-%d", "%d.%m.%Y"]

class OwnedForm(StyledFormMixin, forms.ModelForm):
    revision = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, owner, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner
        self.instance.owner = owner
        self.fields["revision"].initial = self.instance.version if self.instance.pk else 0
        if "student" in self.fields:
            # Keep the current archived student available when editing history.
            student_id = self.instance.student_id if self.instance.pk else self.initial.get("student")
            self.fields["student"].queryset = Student.objects.filter(owner=owner).filter(Q(archived=False) | Q(pk=student_id))
        if "category" in self.fields:
            self.fields["category"].queryset = IncomeCategory.objects.filter(owner=owner)
        self.style_fields()

    def clean(self):
        data = super().clean()
        if self.instance.pk and data.get("revision") != self.instance.version:
            raise ValidationError("Záznam byl mezitím změněn v jiném okně. Zkopírujte rozepsaný text, načtěte aktuální verzi a změny porovnejte.")
        return data

class StudentForm(OwnedForm):
    class Meta:
        model = Student
        fields = ["name", "email", "phone", "language", "level", "default_price", "default_duration",
                  "goal", "motivation", "requirements", "focus", "website_url", "board_url", "notes", "ideas"]

class LessonForm(OwnedForm):
    class Meta:
        model = Lesson
        fields = ["student", "date", "duration", "price", "status", "content", "homework", "next_ideas", "invoiced", "invoice_reference"]

class OtherIncomeForm(OwnedForm):
    class Meta:
        model = OtherIncome
        fields = ["title", "category", "customer", "student", "date", "amount", "notes", "invoiced", "invoice_reference"]

class PaymentForm(OwnedForm):
    submission_id = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)
    class Meta:
        model = Payment
        fields = ["student", "payer", "date", "amount", "method", "notes"]

class AllocationForm(StyledFormMixin, forms.Form):
    submission_id = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)
    target = forms.ChoiceField(label="Lekce nebo služba k úhradě")
    amount = forms.DecimalField(label="Přiřadit částku (Kč)", max_digits=10, decimal_places=2, min_value=0.01)

    def __init__(self, *args, payment, lessons, incomes, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [("", "Vyberte položku…")]
        for lesson in lessons:
            if lesson.outstanding > 0:
                choices.append((f"lesson:{lesson.pk}", f"{lesson.student.name} · {lesson.date:%d. %m. %Y} · zbývá {lesson.outstanding} Kč"))
        for income in incomes:
            if income.outstanding > 0:
                choices.append((f"income:{income.pk}", f"{income.title} · {income.date:%d. %m. %Y} · zbývá {income.outstanding} Kč"))
        self.fields["target"].choices = choices
        self.fields["amount"].initial = payment.available
        self.style_fields()

class SignupForm(StyledFormMixin, UserCreationForm):
    first_name = forms.CharField(label="Vaše jméno", max_length=150)
    email = forms.EmailField(label="E-mail", required=False)
    class Meta:
        model = User
        fields = ["first_name", "username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Přihlašovací jméno"
        self.style_fields()

class ProfileForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Jméno", "last_name": "Příjmení", "email": "E-mail"}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()
