from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    UserAccountViewSet,
    change_password,
    current_user,
    login_view,
    logout_view,
)

router = DefaultRouter()
router.register("users", UserAccountViewSet)

urlpatterns = [
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("me/", current_user, name="current-user"),
    path("change-password/", change_password, name="change-password"),
    path("", include(router.urls)),
]
