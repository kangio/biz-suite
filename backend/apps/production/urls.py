from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProductionWageRecordViewSet

router = DefaultRouter()
router.register("production-wage-records", ProductionWageRecordViewSet)

urlpatterns = [
    path("", include(router.urls)),
]

