from django.urls import path

from .views import app_config, create_backup, system_status

urlpatterns = [
    path("system/app-config/", app_config, name="system-app-config"),
    path("system/status/", system_status, name="system-status"),
    path("system/backups/", create_backup, name="system-create-backup"),
]
