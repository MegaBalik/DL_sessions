"""Carry list context in local links, independently for each browser tab."""

import re

from django.urls import reverse
from django.utils.translation import gettext as _


def route(request, name, *args, **extra):
    query = request.GET
    params = {}
    if query.get("origin") in {"due", "month", "services"}:
        params["origin"] = query["origin"]
        if params["origin"] == "month" and re.fullmatch(
            r"[0-9]{4}-(0[1-9]|1[0-2])", query.get("m", "")
        ):
            params["m"] = query["m"]
    if params.get("origin") == "due" and re.fullmatch("[0-9]{1,18}", query.get("entry", "")):
        params["entry"] = query["entry"]
    if query.get("q"):
        params["q"] = query["q"][:120]
    if query.get("show") == "inactive":
        params["show"] = "inactive"
    if query.get("via") in {"finance", "card"}:
        params["via"] = query["via"]
    if re.fullmatch("[0-9]{1,18}", query.get("detail", "")):
        params["detail"] = query["detail"]
    params.update(extra)
    return reverse(name, args=args, query={k: v for k, v in params.items() if v is not None})


def origin(request, student=None, service=None):
    query = request.GET
    if service and service.student_id and query.get("via") == "finance":
        return route(
            request, "finance", service.student_id, via=None, detail=None
        ) + "#" + service.key, _("Finance studenta")
    if query.get("origin") == "due":
        if re.fullmatch("[0-9]{1,18}", query.get("entry", "")):
            return reverse("due", query={"expanded": 1}, fragment="entry-" + query["entry"]), _(
                "Nezaplaceno"
            )
        anchor = "student-" + str(student.pk) if student else service.key
        return reverse("due", fragment=anchor), _("Nezaplaceno")
    if query.get("origin") == "month":
        return route(request, "reports", origin=None, via=None, detail=None, expanded=1) + (
            "#student-" + str(student.pk) if student else ""
        ), _("Měsíční přehled")
    if service or query.get("origin") == "services":
        return reverse("services", fragment=service.key if service else None), _("Všechny služby")
    return route(
        request,
        "students",
        via=None,
        detail=None,
        show=query.get("show")
        if query.get("show") == "inactive"
        else ("inactive" if not student.active else None),
    ) + "#student-" + str(student.pk), _("Všichni studenti")
