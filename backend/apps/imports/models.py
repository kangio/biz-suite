
from django.conf import settings
from django.db import models


class ImportBatch(models.Model):
    class SourceType(models.TextChoices):
        BACKUP_SQLITE = "backup_sqlite", "Backup SQLite"

    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    source_type = models.CharField(
        max_length=32,
        choices=SourceType.choices,
        default=SourceType.BACKUP_SQLITE,
    )
    source_file = models.CharField(max_length=255)
    import_mode = models.CharField(max_length=32, default="upsert")
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.RUNNING,
    )
    total_rows = models.PositiveIntegerField(default=0)
    created_rows = models.PositiveIntegerField(default=0)
    updated_rows = models.PositiveIntegerField(default=0)
    skipped_rows = models.PositiveIntegerField(default=0)
    error_rows = models.PositiveIntegerField(default=0)
    snapshot_path = models.CharField(max_length=500, blank=True)
    summary = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at", "-id"]

    def __str__(self):
        return f"{self.source_type} {self.status} {self.started_at:%Y-%m-%d %H:%M:%S}"


class ImportError(models.Model):
    batch = models.ForeignKey(
        ImportBatch,
        related_name="errors",
        on_delete=models.CASCADE,
    )
    table_name = models.CharField(max_length=128)
    source_pk = models.CharField(max_length=64, blank=True)
    natural_key = models.CharField(max_length=255, blank=True)
    message = models.TextField()
    row_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.table_name} {self.natural_key}: {self.message}"
