from django.db import models

from apps.inventory.models import Employee


class ProductionWageRecord(models.Model):
    record_no = models.CharField("Record No", max_length=64, unique=True)
    work_date = models.DateField("Work Date")
    employee = models.ForeignKey(
        Employee,
        verbose_name="Employee",
        on_delete=models.PROTECT,
    )
    work_content = models.CharField("Work Content", max_length=255, blank=True)
    piece_count = models.PositiveIntegerField("Piece Count", default=0)
    unit_wage = models.DecimalField(
        "Unit Wage",
        max_digits=14,
        decimal_places=4,
        default=0,
    )
    amount = models.DecimalField(
        "Amount",
        max_digits=14,
        decimal_places=2,
        default=0,
    )
    remark = models.TextField("Remark", blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)
    updated_at = models.DateTimeField("Updated At", auto_now=True)

    class Meta:
        ordering = ["-work_date", "-id"]
        verbose_name = "生产计件记录"
        verbose_name_plural = "生产计件记录"

    def __str__(self):
        return self.record_no
