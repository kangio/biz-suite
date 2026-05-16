
from django.conf import settings
from django.http import JsonResponse


def app_config(request):
    return JsonResponse(
        {
            "app_name": settings.BIZSUITE_APP_NAME,
            "app_title": settings.BIZSUITE_APP_TITLE,
            "company_name": settings.BIZSUITE_COMPANY_NAME,
            "version": settings.BIZSUITE_APP_VERSION,
        }
    )
