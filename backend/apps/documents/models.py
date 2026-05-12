from django.db import models


class BusinessDocument(models.Model):
    class DocumentType(models.TextChoices):
        FINISHED_SALE_OUT = "finished_sale_out", "成品销售出库"
        FINISHED_PRODUCTION_IN = "finished_production_in", "成品入库"
        RAW_PURCHASE_IN = "raw_purchase_in", "原料入库"
        RAW_SALE_OUT = "raw_sale_out", "原料出库"

    class Status(models.TextChoices):
        DRAFT = "draft", "草稿"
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
    partner_name = models.CharField("往来单位", max_length=255, blank=True)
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
        default=Status.DRAFT,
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
