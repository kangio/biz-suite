
from django.contrib import admin

from .models import Employee, Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "contact_name", "phone", "updated_at")
    search_fields = ("code", "name", "contact_name", "phone")
    list_filter = ("created_at", "updated_at")


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "position", "department", "phone", "updated_at")
    search_fields = ("code", "name", "position", "department", "phone")
    list_filter = ("created_at", "updated_at")
