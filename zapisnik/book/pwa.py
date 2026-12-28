from django.conf import settings
from django.http import FileResponse, JsonResponse
from django.utils.translation import get_language
from django.utils.translation import gettext as _


def worker(request):
    return FileResponse(
        (settings.BASE_DIR / "static/sw.js").open("rb"),
        content_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )


def manifest(request):
    return JsonResponse(
        dict(
            id="/",
            name=_("Zápisník lektora"),
            short_name=_("Zápisník"),
            lang=get_language(),
            start_url="/",
            scope="/",
            display="standalone",
            background_color="#ffffff",
            theme_color="#ac1480",
            icons=[
                {"src": "/static/app-icon.svg", "sizes": "any", "type": "image/svg+xml"},
                {"src": "/static/logo.png", "sizes": "500x500", "type": "image/png"},
            ],
        ),
        content_type="application/manifest+json",
    )
