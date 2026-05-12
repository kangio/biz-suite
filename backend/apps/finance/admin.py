
from django.contrib import admin

from .models import PaymentRecord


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
