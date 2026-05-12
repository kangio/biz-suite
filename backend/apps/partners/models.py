from django.db import models


class Customer(models.Model):
    code = models.CharField("编码", max_length=64, unique=True)
    name = models.CharField("客户名称", max_length=255)
    contact_name = models.CharField("联系人", max_length=128, blank=True)
    phone = models.CharField("联系方式", max_length=128, blank=True)
    address = models.CharField("联系地址", max_length=255, blank=True)
    opening_balance = models.DecimalField(
        "期初余额",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    remark = models.TextField("备注", blank=True)
    source_file = models.CharField("来源文件", max_length=255, blank=True)
    source_sheet = models.CharField("来源表", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("来源行号", null=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "客户"
        verbose_name_plural = "客户"

    def __str__(self):
        return f"{self.code} {self.name}"


class Supplier(models.Model):
    code = models.CharField("编码", max_length=64, unique=True)
    name = models.CharField("供应商名称", max_length=255)
    contact_name = models.CharField("联系人", max_length=128, blank=True)
    phone = models.CharField("联系方式", max_length=128, blank=True)
    address = models.CharField("联系地址", max_length=255, blank=True)
    opening_balance = models.DecimalField(
        "期初余额",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    remark = models.TextField("备注", blank=True)
    source_file = models.CharField("来源文件", max_length=255, blank=True)
    source_sheet = models.CharField("来源表", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("来源行号", null=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "供应商"
        verbose_name_plural = "供应商"

    def __str__(self):
        return f"{self.code} {self.name}"
