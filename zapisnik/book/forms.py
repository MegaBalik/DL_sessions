from io import BytesIO
from uuid import uuid4

from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from PIL import Image, ImageOps

from .models import Category, Lesson, Payment, Service, Student, Tutor

STALE = _("Záznam se mezitím změnil. Zkopírujte rozepsaný text a načtěte aktuální verzi.")


class Login(AuthenticationForm):
    username = forms.EmailField(
        label=_("E-mail"),
        widget=forms.EmailInput(attrs={"autocomplete": "username", "autofocus": True}),
    )

    def clean_username(self):
        return self.cleaned_data["username"].lower()


class Signup(BaseUserCreationForm):
    class Meta:
        model = Tutor
        fields = ["email"]

    def clean_email(self):
        return self.cleaned_data["email"].lower()


class Record(forms.ModelForm):
    revision = forms.IntegerField(widget=forms.HiddenInput)
    token = forms.UUIDField(widget=forms.HiddenInput, initial=uuid4)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, label_suffix="", **kwargs)
        self.initial["revision"] = self.instance.version if self.instance.pk else 0
        for field in self.fields.values():
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(
                    format="%Y-%m-%d",
                    attrs={"type": "date", "max": timezone.localdate().isoformat()},
                )
            if isinstance(field, forms.DecimalField):
                field.widget.attrs.update(
                    {"inputmode": "decimal", "min": "0.01" if self._meta.model == Payment else "0"}
                )
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs["rows"] = 3

    def clean(self):
        data = super().clean()
        if data.get("revision") != self.initial["revision"]:
            raise ValidationError(STALE)
        for key in ["date", "received"]:
            if data.get(key) and data[key] > timezone.localdate():
                self.add_error(key, _("Datum nesmí být v budoucnosti."))
        return data


class NewStudent(Record):
    class Meta:
        model = Student
        fields = ["name", "email", "phone", "level", "default_price", "default_duration"]


class Personal(Record):
    class Meta:
        model = Student
        fields = ["name", "email", "phone", "active"]


class Teaching(Record):
    class Meta:
        model = Student
        fields = ["level", "default_price", "default_duration"]


class Goals(Record):
    class Meta:
        model = Student
        fields = ["goal", "notes"]


class LessonForm(Record):
    class Meta:
        model = Lesson
        fields = ["date", "start", "duration", "price", "content", "homework", "next_time"]
        widgets = {"start": forms.TimeInput(format="%H:%M", attrs={"type": "time"})}


class ServiceForm(Record):
    new_category = forms.CharField(label=_("Nová kategorie"), required=False, max_length=80)

    class Meta:
        model = Service
        fields = ["category", "new_category", "date", "price", "customer", "student", "description"]
        widgets = {"student": forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.filter(owner=self.instance.owner)
        self.fields["category"].required = False
        self.fields["student"].queryset = Student.objects.filter(owner=self.instance.owner)
        if self.instance.student_id:
            self.initial["customer"] = self.instance.student.name

    def clean(self):
        data = super().clean()
        if not data.get("category") and not data.get("new_category"):
            self.add_error("category", _("Vyberte nebo vytvořte kategorii."))
        if data.get("student"):
            if data.get("customer") != data["student"].name:
                raise ValidationError(_("Vyberte studenta znovu nebo napište zákazníka ručně."))
            data["customer"] = ""
        return data


class PaymentForm(Record):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        method = self.fields["method"]
        method.choices = [
            ("", _("Neuvedeno")),
            *[(key, label) for key, label in method.choices if key],
        ]

    class Meta:
        model = Payment
        fields = ["date", "amount", "method", "notes"]


class CategoryForm(Record):
    class Meta:
        model = Category
        fields = ["name"]


class AccountForm(Record):
    picture = forms.ImageField(label=_("Profilová fotka"), required=False)
    remove = forms.BooleanField(label=_("Odebrat fotku"), required=False)

    class Meta:
        model = Tutor
        fields = ["first_name", "last_name", "default_price", "default_duration"]

    def clean_picture(self):
        file = self.cleaned_data.get("picture")
        if not file:
            return
        if file.size > 5 * 1024 * 1024 or file.image.width * file.image.height > 18000000:
            raise ValidationError(_("Použijte obrázek do 5 MB a 18 megapixelů."))
        try:
            file.seek(0)
            with Image.open(file) as im:
                thumb = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (320, 320))
                out = BytesIO()
                thumb.save(out, format="JPEG", quality=88)
                return out.getvalue()
        except (OSError, ValueError):
            raise ValidationError(_("Obrázek nelze zpracovat."))
