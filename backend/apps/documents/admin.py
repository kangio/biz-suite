
from django.contrib import admin

from .models import BusinessDocument


@admin.register(BusinessDocument)
class BusinessDocumentAdmin(admin.ModelAdmin):
    list_display = [
        "document_no",
        "document_type",
        "document_date",
        "partner_name",
        "total_amount",
        "status",
    ]
    list_filter = ["document_type", "status", "document_date"]
    search_fields = ["document_no", "partner_name"]
