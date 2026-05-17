
from django.contrib import admin

from .models import BusinessDocument, BusinessDocumentLine


class BusinessDocumentLineInline(admin.TabularInline):
    model = BusinessDocumentLine
    extra = 0


@admin.register(BusinessDocument)
class BusinessDocumentAdmin(admin.ModelAdmin):
    inlines = [BusinessDocumentLineInline]
    list_display = [
        "document_no",
        "document_type",
        "document_date",
        "partner_name",
        "delivery_person",
        "handler",
        "total_amount",
        "status",
    ]
    list_filter = ["document_type", "status", "document_date"]
    search_fields = ["document_no", "partner_name"]
