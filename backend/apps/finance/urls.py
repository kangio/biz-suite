from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PaymentRecordViewSet

router = DefaultRouter()
router.register("payments", PaymentRecordViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
