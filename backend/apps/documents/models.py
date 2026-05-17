from django.db import models

from apps.partners.models import Customer, Supplier
from apps.products.models import Item


class BusinessDocument(models.Model):
    class DocumentType(models.TextChoices):
        FINISHED_SALE_OUT = "finished_sale_out", "Finished Sale Out"
        FINISHED_PRODUCTION_IN = "finished_production_in", "Finished Production In"
        RAW_PURCHASE_IN = "raw_purchase_in", "Raw Purchase In"
        RAW_SALE_OUT = "raw_sale_out", "Raw Sale Out"

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        VOID = "void", "Void"

    document_no = models.CharField("Document No", max_length=64, unique=True)
    document_type = models.CharField(
        "Document Type",
        max_length=32,
        choices=DocumentType.choices,
        default=DocumentType.FINISHED_SALE_OUT,
    )
    document_date = models.DateField("Document Date")
    customer = models.ForeignKey(
        Customer,
        verbose_name="Customer",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    supplier = models.ForeignKey(
        Supplier,
        verbose_name="Supplier",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    partner_code = models.CharField("Partner Code", max_length=64, blank=True)
    partner_name = models.CharField("Partner Name", max_length=255, blank=True)
    contact_name = models.CharField("Contact", max_length=128, blank=True)
    phone = models.CharField("Phone", max_length=128, blank=True)
    address = models.CharField("Address", max_length=255, blank=True)
    shipping_method = models.CharField("Shipping Method", max_length=128, blank=True)
    delivery_person = models.CharField(
        "Delivery Person",
        max_length=128,
        blank=True,
        default="",
    )
    handler = models.CharField("Handler", max_length=128, blank=True, default="")
    total_amount = models.DecimalField(
        "Total Amount",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    status = models.CharField(
        "Status",
        max_length=16,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    remark = models.TextField("Remark", blank=True)
    source_file = models.CharField("Source File", max_length=255, blank=True)
    source_sheet = models.CharField("Source Sheet", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("Source Row", null=True, blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)
    updated_at = models.DateTimeField("Updated At", auto_now=True)

    class Meta:
        ordering = ["-document_date", "-id"]
        verbose_name = "Business Document"
        verbose_name_plural = "Business Documents"

    def __str__(self):
        return self.document_no


class BusinessDocumentLine(models.Model):
    document = models.ForeignKey(
        BusinessDocument,
        related_name="lines",
        on_delete=models.CASCADE,
    )
    line_no = models.PositiveIntegerField("Line No")
    warehouse = models.CharField("Warehouse", max_length=128, blank=True)
    business_type = models.CharField("Business Type", max_length=128, blank=True)
    item = models.ForeignKey(
        Item,
        verbose_name="Item",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    item_code = models.CharField("Item Code", max_length=64, blank=True)
    item_name = models.CharField("Item Name", max_length=255, blank=True)
    spec = models.CharField("Spec", max_length=255, blank=True)
    unit = models.CharField("Unit", max_length=32, blank=True)
    unit_price = models.DecimalField("Unit Price", max_digits=14, decimal_places=4, default=0)
    quantity = models.IntegerField("Quantity", default=0)
    discount_rate = models.DecimalField("Discount Rate", max_digits=8, decimal_places=4, default=1)
    amount = models.DecimalField("Amount", max_digits=14, decimal_places=2, default=0)
    remark = models.CharField("Remark", max_length=255, blank=True)
    source_row = models.PositiveIntegerField("Source Row", null=True, blank=True)

    class Meta:
        ordering = ["line_no", "id"]
        unique_together = [("document", "line_no")]
        verbose_name = "Business Document Line"
        verbose_name_plural = "Business Document Lines"

    def __str__(self):
        return f"{self.document.document_no}-{self.line_no}"
