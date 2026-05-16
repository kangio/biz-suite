from django.conf import settings
from django.http import HttpResponse, JsonResponse


def health_check(request):
    return JsonResponse({"status": "ok"})


def frontend_index(request):
    index_path = settings.FRONTEND_DIST_DIR / "index.html"
    if not index_path.exists():
        return HttpResponse(
            "Frontend build not found. Run `pixi run frontend-build`.",
            status=503,
        )

    return HttpResponse(
        index_path.read_text(encoding="utf-8"),
        content_type="text/html",
    )
