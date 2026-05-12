from django.db import models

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
