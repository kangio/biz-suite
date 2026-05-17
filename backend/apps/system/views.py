
import sqlite3
from pathlib import Path

from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import BackupRecord


def backup_payload(record):
    if not record:
        return None
    return {
        "id": record.id,
        "backup_type": record.backup_type,
        "backup_type_label": record.get_backup_type_display(),
        "status": record.status,
        "status_label": record.get_status_display(),
        "file_path": record.file_path,
        "file_size": record.file_size,
        "operator": record.operator.username if record.operator else "",
        "error_message": record.error_message,
        "created_at": record.created_at.isoformat(),
    }


@require_GET
def app_config(request):
    return JsonResponse(
        {
            "app_name": settings.BIZSUITE_APP_NAME,
            "app_title": settings.BIZSUITE_APP_TITLE,
            "company_name": settings.BIZSUITE_COMPANY_NAME,
            "version": settings.BIZSUITE_APP_VERSION,
        }
    )


@require_GET
def system_status(request):
    latest_backup = BackupRecord.objects.order_by("-created_at", "-id").first()
    latest_success_backup = BackupRecord.objects.filter(
        status=BackupRecord.Status.SUCCESS
    ).first()
    return JsonResponse(
        {
            "database": "sqlite",
            "service": "local",
            "latest_backup": backup_payload(latest_backup),
            "latest_success_backup": backup_payload(latest_success_backup),
        }
    )


@csrf_exempt
@require_POST
def create_backup(request):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "请先登录后再执行备份"}, status=401)

    backup_root = Path(settings.BACKUP_ROOT)
    db_path = Path(settings.DATABASES["default"]["NAME"])
    operator = request.user

    try:
        backup_root.mkdir(parents=True, exist_ok=True)

        timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S_%f")
        backup_file = backup_root / f"app_{timestamp}.sqlite3"

        if db_path.exists():
            with sqlite3.connect(db_path) as source:
                with sqlite3.connect(backup_file) as target:
                    source.backup(target)
        else:
            connection.ensure_connection()
            with sqlite3.connect(backup_file) as target:
                for statement in connection.connection.iterdump():
                    target.execute(statement)
                target.commit()

        file_size = backup_file.stat().st_size
        try:
            file_path = str(backup_file.relative_to(settings.ROOT_DIR))
        except ValueError:
            file_path = str(backup_file)

        record = BackupRecord.objects.create(
            backup_type=BackupRecord.BackupType.MANUAL,
            status=BackupRecord.Status.SUCCESS,
            file_path=file_path,
            file_size=file_size,
            database_path=str(db_path),
            operator=operator,
        )
        return JsonResponse({"backup": backup_payload(record)}, status=201)
    except Exception as exc:
        record = BackupRecord.objects.create(
            backup_type=BackupRecord.BackupType.MANUAL,
            status=BackupRecord.Status.FAILED,
            database_path=str(db_path),
            operator=operator,
            error_message=str(exc),
        )
        return JsonResponse({"backup": backup_payload(record), "detail": str(exc)}, status=500)
