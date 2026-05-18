from django.urls import path

from .views import (
    app_config,
    complete_setup,
    create_backup,
    setup_status,
    system_status,
)

urlpatterns = [
    path("system/app-config/", app_config, name="system-app-config"),
    path("system/setup-status/", setup_status, name="system-setup-status"),
    path("system/setup/", complete_setup, name="system-setup"),
    path("system/status/", system_status, name="system-status"),
    path("system/backups/", create_backup, name="system-create-backup"),
]
