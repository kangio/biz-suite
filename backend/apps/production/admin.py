from django.contrib import admin

from .models import ProductionWageRecord


@admin.register(ProductionWageRecord)
class ProductionWageRecordAdmin(admin.ModelAdmin):
    list_display = [
        "record_no",
        "work_date",
        "employee",
        "piece_count",
        "unit_wage",
        "amount",
    ]
    list_filter = ["work_date"]
    search_fields = ["record_no", "employee__code", "employee__name", "work_content"]

