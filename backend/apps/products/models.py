from django.db import models


class Item(models.Model):
    class ItemType(models.TextChoices):
        RAW_MATERIAL = "raw_material", "Raw Material"
        FINISHED_GOOD = "finished_good", "Finished Good"

    code = models.CharField("Code", max_length=64, unique=True)
    name = models.CharField("Name", max_length=255)
    spec = models.CharField("Spec", max_length=255, blank=True)
    unit = models.CharField("Unit", max_length=32, blank=True)
    item_type = models.CharField("Type", max_length=32, choices=ItemType.choices)
    sale_price = models.DecimalField("Sale Price", max_digits=14, decimal_places=4, default=0)
    purchase_price = models.DecimalField(
        "Purchase Price",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    category = models.CharField("Category", max_length=128, blank=True)
    current_qty = models.IntegerField("Current Qty", default=0)
    stock_warning_qty = models.IntegerField("Stock Warning Qty", default=0)
    opening_qty = models.IntegerField("Opening Qty", default=0)
    opening_unit_price = models.DecimalField(
        "Opening Unit Price",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    opening_amount = models.DecimalField(
        "Opening Amount",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    source_file = models.CharField("Source File", max_length=255, blank=True)
    source_sheet = models.CharField("Source Sheet", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("Source Row", null=True, blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)
    updated_at = models.DateTimeField("Updated At", auto_now=True)

    class Meta:
        ordering = ["item_type", "code"]
        verbose_name = "Item"
        verbose_name_plural = "Items"

    def __str__(self):
        return f"{self.code} {self.name}"
