from django.db import models

from apps.documents.models import BusinessDocument
from apps.partners.models import Customer, Supplier


class PaymentRecord(models.Model):
    class PaymentType(models.TextChoices):
        RECEIVE = "receive", "收款"
        PAY = "pay", "付款"

    payment_no = models.CharField("收付单号", max_length=64, unique=True)
    payment_type = models.CharField("类型", max_length=16, choices=PaymentType.choices)
    payment_date = models.DateField("日期")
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
    partner_code = models.CharField("编号", max_length=64, blank=True)
    partner_name = models.CharField("往来单位", max_length=255)
    amount = models.DecimalField("金额", max_digits=14, decimal_places=2)
    account = models.CharField("账户", max_length=128, blank=True)
    payment_method = models.CharField("收付方式", max_length=128, blank=True)
    remark = models.TextField("备注", blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["-payment_date", "-id"]
        verbose_name = "收付记录"
        verbose_name_plural = "收付记录"

    def __str__(self):
        return self.payment_no


class InvoiceRecord(models.Model):
    class InvoiceStatus(models.TextChoices):
        PENDING = "pending", "待开票"
        ISSUED = "issued", "已开票"
        VOID = "void", "已作废"

    class InvoiceType(models.TextChoices):
        NORMAL = "normal", "普票"
        SPECIAL = "special", "专票"

    record_no = models.CharField("编号", max_length=64, unique=True)
    invoice_no = models.CharField("发票号码", max_length=64, blank=True)
    invoice_date = models.DateField("开票日期")
    customer = models.ForeignKey(
        Customer,
        verbose_name="客户",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
    )
    business_document = models.ForeignKey(
        BusinessDocument,
        verbose_name="销售单据",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    partner_code = models.CharField("客户编码", max_length=64, blank=True)
    partner_name = models.CharField("客户名称", max_length=255)
    invoice_type = models.CharField(
        "发票类型",
        max_length=16,
        choices=InvoiceType.choices,
        default=InvoiceType.NORMAL,
    )
    amount = models.DecimalField("开票金额", max_digits=14, decimal_places=2)
    status = models.CharField(
        "开票状态",
        max_length=16,
        choices=InvoiceStatus.choices,
        default=InvoiceStatus.ISSUED,
    )
    remark = models.TextField("备注", blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]
        verbose_name = "开票记录"
        verbose_name_plural = "开票记录"

    def __str__(self):
        return self.record_no
