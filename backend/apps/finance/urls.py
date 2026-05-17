from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InvoiceRecordViewSet, PaymentRecordViewSet

router = DefaultRouter()
router.register("payments", PaymentRecordViewSet)
router.register("invoices", InvoiceRecordViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
