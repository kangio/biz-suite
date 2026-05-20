from django.urls import path

from .views import customer_reconciliation, supplier_reconciliation

urlpatterns = [
    path("reports/customer-reconciliation/", customer_reconciliation),
    path("reports/supplier-reconciliation/", supplier_reconciliation),
]
