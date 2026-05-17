from django.urls import path

from .views import customer_reconciliation

urlpatterns = [
    path("reports/customer-reconciliation/", customer_reconciliation),
]
