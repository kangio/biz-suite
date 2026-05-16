from django.contrib import admin
from django.urls import include, path, re_path

from .views import frontend_index, health_check

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/", include("apps.partners.urls")),
    path("api/", include("apps.products.urls")),
    path("api/", include("apps.documents.urls")),
    path("api/", include("apps.inventory.urls")),
    path("api/", include("apps.finance.urls")),
    path("api/", include("apps.production.urls")),
    path("api/", include("apps.imports.urls")),
    path("api/", include("apps.reports.urls")),
    path("api/", include("apps.system.urls")),
    path("", frontend_index, name="frontend-index"),
    re_path(r"^(?!api/|admin/|static/|media/).*$", frontend_index, name="frontend-spa"),
]
