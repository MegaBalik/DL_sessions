from django.utils import timezone

def navigation(request):
    route = request.resolver_match.url_name if request.resolver_match else ""
    return {"current_route": route, "today": timezone.localdate(), "app_name": "Lektorský zápisník",
            "saved_draft_path": request.session.pop("saved_draft_path", ""),
            "is_demo": request.user.is_authenticated and request.user.groups.filter(name="Local demo").exists()}
