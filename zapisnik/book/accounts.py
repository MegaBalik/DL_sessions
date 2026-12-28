import hashlib
import secrets
import time
from datetime import timedelta
from smtplib import SMTPException

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.views import LoginView, PasswordResetView
from django.contrib.sessions.models import Session
from django.core.mail import send_mail
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_noop
from django.views.decorators.http import require_POST

from . import forms
from .ledger import editor, persist
from .models import Attempt, Category, Lesson, Payment, Service, Student, Tutor
from .views import own, page

CATEGORIES = [
    gettext_noop("Překlad"),
    gettext_noop("Korektura"),
    gettext_noop("Tlumočení"),
    gettext_noop("Školení"),
    gettext_noop("Storno"),
    gettext_noop("Ostatní"),
]


def initialize(owner):
    Category.objects.bulk_create([Category(owner=owner, name=_(name)) for name in CATEGORIES])


@transaction.atomic
def limited(request, key, limit=8):
    digest = hashlib.sha256(
        (request.META.get("REMOTE_ADDR", "") + ":" + key.lower().strip()).encode()
    ).hexdigest()
    entry, _created = Attempt.objects.select_for_update().get_or_create(key=digest)
    if entry.started < timezone.now() - timedelta(minutes=15):
        entry.count, entry.started = 0, timezone.now()
    entry.count += 1
    entry.save()
    return entry.count > limit


def blocked(request):
    return render(
        request,
        "error.html",
        {"error": _("Příliš mnoho pokusů. Zkuste to za 15 minut.")},
        status=429,
    )


class SignIn(LoginView):
    template_name = "auth.html"
    authentication_form = forms.Login
    redirect_authenticated_user = True
    extra_context = {"signin": True}

    def post(self, request, *args, **kwargs):
        if limited(request, "login:" + request.POST.get("username", "")):
            return blocked(request)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        key = "login:" + form.cleaned_data["username"]
        digest = hashlib.sha256(
            (self.request.META.get("REMOTE_ADDR", "") + ":" + key).encode()
        ).hexdigest()
        Attempt.objects.filter(key=digest).delete()
        return super().form_valid(form)


class Reset(PasswordResetView):
    template_name = "auth.html"
    email_template_name = "reset.txt"
    subject_template_name = "subject.txt"

    def post(self, request, *args, **kwargs):
        if limited(request, "reset", 5):
            return blocked(request)
        return super().post(request, *args, **kwargs)


def challenge(request, key, email, **data):
    code = f"{secrets.randbelow(1000000):06d}"
    title = _("Ověření e-mailu") if key == "signup" else _("Zrušení účtu")
    try:
        send_mail(
            _("Zápisník lektora") + " · " + title,
            title + "\n" + _("Váš jednorázový kód je %(code)s. Platí 10 minut.") % {"code": code},
            None,
            [email],
        )
    except (OSError, SMTPException):
        messages.error(request, _("E-mail se nepodařilo odeslat. Zkuste to později."))
        return False
    request.session[key] = dict(
        data, code=make_password(code), until=time.time() + 600, tries=0, email=email
    )
    return True


def verify(request, key):
    info = request.session.get(key, {})
    if info.get("until", 0) < time.time() or not info.get("code") or info["tries"] >= 5:
        request.session.pop(key, None)
        messages.error(request, _("Kód už neplatí. Začněte prosím znovu."))
        return
    info["tries"] += 1
    request.session.modified = True
    if check_password(request.POST.get("code", ""), info["code"]):
        info.pop("code")
        return info
    messages.error(request, _("Kód nesouhlasí."))


def signup(request):
    if request.user.is_authenticated:
        return redirect("students")
    form = forms.Signup(request.POST or None)
    if request.method == "POST":
        if limited(request, "signup", 8):
            return blocked(request)
        if form.is_valid():
            if challenge(
                request,
                "signup",
                form.cleaned_data["email"],
                password=make_password(form.cleaned_data["password1"]),
            ):
                return redirect("verify")
    return render(request, "auth.html", {"form": form, "title": _("Vytvořit účet"), "signup": True})


def activate(request):
    if request.user.is_authenticated:
        return redirect("students")
    if not request.session.get("signup"):
        return redirect("signup")
    if request.method == "POST":
        data = verify(request, "signup")
        if data:
            with transaction.atomic():
                tutor, created = Tutor.objects.get_or_create(
                    email=data["email"], defaults=dict(password=data["password"], verified=True)
                )
                if created:
                    initialize(tutor)
            request.session.pop("signup", None)
            if created:
                login(request, tutor)
                return redirect("students")
            return redirect("login")
        return redirect("verify")
    return render(request, "auth.html", {"title": _("Ověřit e-mail"), "code": True})


@login_required
@require_POST
def signout(request):
    scope = str(request.user.scope)
    logout(request)
    request.session["clear_scope"] = scope
    return redirect("login")


@login_required
def photo(request):
    if not request.user.photo:
        raise Http404
    return HttpResponse(bytes(request.user.photo), content_type="image/jpeg")


@editor
def account(request):
    form = forms.AccountForm(request.POST or None, request.FILES or None, instance=request.user)
    if form.is_valid():
        if form.cleaned_data["remove"]:
            request.user.photo = b""
        elif form.cleaned_data["picture"]:
            request.user.photo = form.cleaned_data["picture"]
        persist(request.user)
        messages.success(request, _("Nastavení je uložené."))
        return redirect("account")
    return page(
        request,
        "account",
        _("Můj účet"),
        area="account",
        art="coffee",
        form=form,
        categories=Category.objects.filter(owner=request.user),
    )


@editor
def category(request, pk=None):
    item = own(request, Category, pk) if pk else Category(owner=request.user)
    form = forms.CategoryForm(request.POST or None, instance=item)
    if form.is_valid():
        if (
            Category.objects.filter(owner=request.user, name__iexact=item.name)
            .exclude(pk=item.pk)
            .exists()
        ):
            form.add_error("name", _("Tato kategorie už existuje."))
        else:
            persist(item)
            return redirect(reverse("account") + "#categories")
    return page(
        request,
        "edit",
        _("Přejmenovat kategorii") if pk else _("Přidat kategorii"),
        form=form,
        area="account",
        art="work",
        back=reverse("account") + "#categories",
    )


@login_required
def close(request):
    user = request.user
    info = request.session.get("close", {})
    if (
        info.get("uid") != user.pk
        or info.get("until", 0) < time.time()
        or info.get("email") != user.email
    ):
        request.session.pop("close", None)
        info = {}
    if request.method == "POST":
        step = request.POST.get("step")
        if step == "cancel":
            request.session.pop("close", None)
            return redirect("account")
        if step == "password" and not info:
            if limited(request, "close:" + user.email):
                return blocked(request)
            if user.verified and user.check_password(request.POST.get("password", "")):
                challenge(request, "close", user.email, uid=user.pk)
            else:
                messages.error(request, _("Heslo není správné nebo e-mail není ověřený."))
        elif step == "code" and info.get("code"):
            if verify(request, "close"):
                info["confirmed"] = secrets.token_urlsafe(32)
        elif (
            step == "delete"
            and info.get("confirmed")
            and secrets.compare_digest(
                request.POST.get("confirmation", "").encode(), info["confirmed"].encode()
            )
        ):
            scope = str(user.scope)
            with transaction.atomic():
                tutor = get_object_or_404(Tutor.objects.select_for_update(), pk=user.pk)
                for session in Session.objects.filter(expire_date__gt=timezone.now()).iterator():
                    if session.get_decoded().get("_auth_user_id") == str(user.pk):
                        session.delete()
                for model in (Payment, Lesson, Service, Student, Category):
                    model.objects.filter(owner=tutor).delete()
                tutor.delete()
            logout(request)
            request.session["clear_scope"] = scope
            return redirect("login")
        return redirect("close")
    return page(
        request,
        "close",
        _("Zrušit účet"),
        area="account",
        art="coffee",
        info=info,
        counts=[
            (label, model.objects.filter(owner=user).count())
            for label, model in [
                (_("Studenti"), Student),
                (_("Lekce"), Lesson),
                (_("Platby"), Payment),
                (_("Služby"), Service),
            ]
        ],
    )
