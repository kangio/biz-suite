
from django.conf import settings
from django.db import models


class BackupRecord(models.Model):
    class BackupType(models.TextChoices):
        MANUAL = "manual", "手动"
        AUTO = "auto", "自动"

    class Status(models.TextChoices):
        SUCCESS = "success", "成功"
        FAILED = "failed", "失败"

    backup_type = models.CharField(
        "备份类型",
        max_length=16,
        choices=BackupType.choices,
        default=BackupType.MANUAL,
    )
    status = models.CharField("状态", max_length=16, choices=Status.choices)
    file_path = models.CharField("文件路径", max_length=500, blank=True)
    file_size = models.PositiveBigIntegerField("文件大小", default=0)
    database_path = models.CharField(
        "数据库路径",
        max_length=500,
        default=str(settings.DATABASES["default"]["NAME"]),
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="操作人",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    error_message = models.TextField("错误信息", blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "备份记录"
        verbose_name_plural = "备份记录"

    def __str__(self):
        return f"{self.get_backup_type_display()}备份 {self.get_status_display()} {self.created_at:%Y-%m-%d %H:%M:%S}"
