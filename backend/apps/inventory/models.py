from django.db import models


class Warehouse(models.Model):
    code = models.CharField("Code", max_length=64, unique=True)
    name = models.CharField("Warehouse Name", max_length=255)
    contact_name = models.CharField("Contact", max_length=128, blank=True)
    phone = models.CharField("Phone", max_length=128, blank=True)
    address = models.CharField("Address", max_length=255, blank=True)
    remark = models.TextField("Remark", blank=True)
    source_file = models.CharField("Source File", max_length=255, blank=True)
    source_sheet = models.CharField("Source Sheet", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("Source Row", null=True, blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)
    updated_at = models.DateTimeField("Updated At", auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "Warehouse"
        verbose_name_plural = "Warehouses"

    def __str__(self):
        return f"{self.code} {self.name}"


class Employee(models.Model):
    code = models.CharField("Code", max_length=64, unique=True)
    name = models.CharField("Employee Name", max_length=255)
    phone = models.CharField("Phone", max_length=128, blank=True)
    position = models.CharField("Position", max_length=128, blank=True)
    department = models.CharField("Department", max_length=128, blank=True)
    remark = models.TextField("Remark", blank=True)
    source_file = models.CharField("Source File", max_length=255, blank=True)
    source_sheet = models.CharField("Source Sheet", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("Source Row", null=True, blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)
    updated_at = models.DateTimeField("Updated At", auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "Employee"
        verbose_name_plural = "Employees"

    def __str__(self):
        return f"{self.code} {self.name}"
