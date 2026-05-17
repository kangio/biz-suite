
from django.contrib import admin

from .models import BackupRecord


@admin.register(BackupRecord)
class BackupRecordAdmin(admin.ModelAdmin):
    list_display = [
        "created_at",
        "backup_type",
        "status",
        "file_size",
        "operator",
        "file_path",
    ]
    list_filter = ["backup_type", "status", "created_at"]
    search_fields = ["file_path", "error_message", "operator__username"]
    readonly_fields = ["created_at"]
