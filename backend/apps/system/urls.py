from django.urls import path

from .views import app_config

urlpatterns = [
    path("system/app-config/", app_config, name="system-app-config"),
]
