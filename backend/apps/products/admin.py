
from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = [
        "code",
        "name",
        "spec",
        "unit",
        "item_type",
        "current_qty",
        "opening_qty",
    ]
    list_filter = ["item_type", "category"]
    search_fields = ["code", "name", "spec"]
