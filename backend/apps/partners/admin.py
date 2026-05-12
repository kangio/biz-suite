
from django.contrib import admin

from .models import Customer, Supplier


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "contact_name", "phone", "opening_balance"]
    search_fields = ["code", "name", "contact_name", "phone"]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "contact_name", "phone", "opening_balance"]
    search_fields = ["code", "name", "contact_name", "phone"]
