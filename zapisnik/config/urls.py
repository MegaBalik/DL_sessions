from django.contrib.auth import views as auth
from django.urls import path, reverse_lazy
from django.views.i18n import JavaScriptCatalog

from book import accounts as a
from book import pwa
from book import views as v
from book.models import Lesson, Payment, Service

urlpatterns = [
    path("", v.students, name="students"),
    path("student/novy/", v.student_edit, name="student_new"),
    path("student/<int:pk>/", v.student, name="card"),
    path("student/<int:pk>/finance/", v.student, {"tab": "finance"}, name="finance"),
    path("student/<int:pk>/profil/", v.student, {"tab": "profile"}, name="profile"),
    path("student/<int:pk>/profil/<str:section>/", v.student_edit, name="student_edit"),
    path("student/<int:sid>/lekce/", v.charge_edit, {"model": Lesson}, name="lesson_new"),
    path("student/<int:sid>/platba/", v.payment, name="payment_new"),
    path("lekce/<int:pk>/", v.charge_edit, {"model": Lesson}, name="lesson_edit"),
    path("lekce/<int:pk>/uhrada/", v.settle, {"model": Lesson}, name="lesson_pay"),
    path("lekce/<int:pk>/smazat/", v.delete, {"model": Lesson}, name="lesson_delete"),
    path("platba/<int:pk>/", v.payment, name="payment"),
    path("platba/<int:pk>/smazat/", v.delete, {"model": Payment}, name="payment_delete"),
    path("sluzby/", v.services, name="services"),
    path("sluzby/nova/", v.charge_edit, {"model": Service}, name="service_new"),
    path("sluzby/<int:pk>/", v.service, name="service"),
    path("sluzby/<int:pk>/upravit/", v.charge_edit, {"model": Service}, name="service_edit"),
    path("sluzby/<int:pk>/uhrada/", v.settle, {"model": Service}, name="service_pay"),
    path("sluzby/<int:pk>/smazat/", v.delete, {"model": Service}, name="service_delete"),
    path("prehledy/", v.reports, name="reports"),
    path("prehledy/rok/", v.reports, {"mode": "year"}, name="year"),
    path("prehledy/nezaplaceno/", v.reports, {"mode": "due"}, name="due"),
    path("ucet/", a.account, name="account"),
    path("ucet/fotka/", a.photo, name="photo"),
    path("ucet/kategorie/", a.category, name="category"),
    path("ucet/kategorie/<int:pk>/", a.category, name="rename"),
    path("ucet/zrusit/", a.close, name="close"),
    path(
        "ucet/heslo/",
        auth.PasswordChangeView.as_view(
            template_name="auth.html", success_url=reverse_lazy("password_changed")
        ),
        name="password_change",
    ),
    path(
        "ucet/ulozeno/",
        auth.PasswordChangeDoneView.as_view(template_name="auth.html"),
        name="password_changed",
    ),
    path("prihlaseni/", a.SignIn.as_view(), name="login"),
    path("registrace/", a.signup, name="signup"),
    path("overeni/", a.activate, name="verify"),
    path("odhlaseni/", a.signout, name="logout"),
    path("obnova/", a.Reset.as_view(), name="password_reset"),
    path(
        "obnova/odeslano/",
        auth.PasswordResetDoneView.as_view(template_name="auth.html"),
        name="password_reset_done",
    ),
    path(
        "obnova/<uidb64>/<token>/",
        auth.PasswordResetConfirmView.as_view(template_name="auth.html"),
        name="password_reset_confirm",
    ),
    path(
        "obnoveno/",
        auth.PasswordResetCompleteView.as_view(template_name="auth.html"),
        name="password_reset_complete",
    ),
    path("jsi18n/", JavaScriptCatalog.as_view(), name="jsi18n"),
    path("sw.js", pwa.worker, name="worker"),
    path("manifest.webmanifest", pwa.manifest, name="manifest"),
]
