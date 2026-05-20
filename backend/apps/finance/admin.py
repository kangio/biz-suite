
from django.contrib import admin

from .models import InvoiceRecord, PaymentRecord


@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = [
        "payment_no",
        "payment_type",
        "payment_date",
        "partner_name",
        "amount",
        "account",
        "payment_method",
    ]
    list_filter = ["payment_type", "payment_date", "payment_method"]
    search_fields = ["payment_no", "partner_code", "partner_name"]


@admin.register(InvoiceRecord)
class InvoiceRecordAdmin(admin.ModelAdmin):
    list_display = [
        "record_no",
        "invoice_no",
        "invoice_date",
        "partner_name",
        "invoice_type",
        "business_document",
        "amount",
        "status",
    ]
    list_filter = ["status", "invoice_type", "invoice_date"]
    search_fields = ["record_no", "invoice_no", "partner_code", "partner_name"]
