from django.db import models


class Item(models.Model):
    class ItemType(models.TextChoices):
        RAW_MATERIAL = "raw_material", "原料"
        FINISHED_GOOD = "finished_good", "成品"

    code = models.CharField("货品编码", max_length=64, unique=True)
    name = models.CharField("货品名称", max_length=255)
    spec = models.CharField("规格/型号", max_length=255, blank=True)
    unit = models.CharField("单位", max_length=32, blank=True)
    item_type = models.CharField("类型", max_length=32, choices=ItemType.choices)
    sale_price = models.DecimalField(
        "售价",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    purchase_price = models.DecimalField(
        "进价",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    category = models.CharField("类别", max_length=128, blank=True)
    current_qty = models.DecimalField(
        "实时库存",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    stock_warning_qty = models.DecimalField(
        "库存下限设置",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    opening_qty = models.DecimalField(
        "期初数量",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    opening_unit_price = models.DecimalField(
        "期初单价",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    opening_amount = models.DecimalField(
        "期初金额",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    source_file = models.CharField("来源文件", max_length=255, blank=True)
    source_sheet = models.CharField("来源表", max_length=128, blank=True)
    source_row = models.PositiveIntegerField("来源行号", null=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        ordering = ["item_type", "code"]
        verbose_name = "货品"
        verbose_name_plural = "货品"

    def __str__(self):
        return f"{self.code} {self.name}"
