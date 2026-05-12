from django.db import models

from apps.partners.models import Customer, Supplier
from apps.products.models import Item


class BusinessDocument(models.Model):
    class DocumentType(models.TextChoices):
        FINISHED_SALE_OUT = "finished_sale_out", "成品销售出库"
        FINISHED_PRODUCTION_IN = "finished_production_in", "成品入库"
        RAW_PURCHASE_IN = "raw_purchase_in", "原料入库"
        RAW_SALE_OUT = "raw_sale_out", "原料出库"

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "已确认"
        VOID = "void", "已作废"

    document_no = models.CharField("单号", max_length=64, unique=True)
    document_type = models.CharField(
        "单据类型",
        max_length=32,
        choices=DocumentType.choices,
        default=DocumentType.FINISHED_SALE_OUT,
    )
    document_date = models.DateField("单据日期")
    customer = models.ForeignKey(
        Customer,
        verbose_name="客户",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    supplier = models.ForeignKey(
        Supplier,
        verbose_name="供应商",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    partner_code = models.CharField("往来单位编码", max_length=64, blank=True)
    partner_name = models.CharField("往来单位", max_length=255, blank=True)
    contact_name = models.CharField("联系人", max_length=128, blank=True)
    phone = models.CharField("联系电话", max_length=128, blank=True)
    address = models.CharField("地址", max_length=255, blank=True)
    shipping_method = models.CharField("运输方式", max_length=128, blank=True)
    total_amount = models.DecimalField(
        "合计金额",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    status = models.CharField(
        "状态",
        max_length=16,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    remark = models.TextField("备注", blank=True)
    source_file = models.CharField("来源文件", max_length=255, blank=True)
    source_sheet = models.CharField("来源表", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("来源行号", null=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["-document_date", "-id"]
        verbose_name = "业务单据"
        verbose_name_plural = "业务单据"

    def __str__(self):
        return self.document_no


class BusinessDocumentLine(models.Model):
    document = models.ForeignKey(
        BusinessDocument,
        related_name="lines",
        on_delete=models.CASCADE,
    )
    line_no = models.PositiveIntegerField("行号")
    warehouse = models.CharField("仓库", max_length=128, blank=True)
    business_type = models.CharField("业务类型", max_length=128, blank=True)
    item = models.ForeignKey(
        Item,
        verbose_name="货品",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    item_code = models.CharField("编码", max_length=64, blank=True)
    item_name = models.CharField("名称", max_length=255, blank=True)
    spec = models.CharField("规格型号", max_length=255, blank=True)
    unit = models.CharField("单位", max_length=32, blank=True)
    unit_price = models.DecimalField("单价", max_digits=14, decimal_places=4, default=0)
    quantity = models.DecimalField("数量", max_digits=14, decimal_places=4, default=0)
    discount_rate = models.DecimalField(
        "折扣",
        max_digits=8,
        decimal_places=4,
        default=1,
    )
    amount = models.DecimalField("金额", max_digits=14, decimal_places=2, default=0)
    remark = models.CharField("备注", max_length=255, blank=True)
    source_row = models.PositiveIntegerField("来源行号", null=True, blank=True)

    class Meta:
        ordering = ["line_no", "id"]
        unique_together = [("document", "line_no")]
        verbose_name = "单据明细"
        verbose_name_plural = "单据明细"

    def __str__(self):
        return f"{self.document.document_no}-{self.line_no}"
