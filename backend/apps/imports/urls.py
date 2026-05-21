from django.urls import path

from .views import import_backup

urlpatterns = [
    path("imports/backup/", import_backup, name="imports-backup"),
]
