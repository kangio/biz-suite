import json
import sqlite3
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.db import connection
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import BackupRecord, SystemSetting

SETUP_COMPLETED_KEY = "setup_completed"
COMPANY_NAME_KEY = "company_name"
APP_TITLE_KEY = "app_title"


def get_setting(key, default=""):
    setting = SystemSetting.objects.filter(key=key).first()
    return setting.value if setting else default


def set_setting(key, value):
    SystemSetting.objects.update_or_create(key=key, defaults={"value": value})


def setup_completed():
    if get_setting(SETUP_COMPLETED_KEY) != "1":
        return False
    return get_user_model().objects.filter(username="admin", is_active=True).exists()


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
    company_name = get_setting(COMPANY_NAME_KEY, settings.BIZSUITE_COMPANY_NAME)
    app_title = get_setting(APP_TITLE_KEY, settings.BIZSUITE_APP_TITLE)
    return JsonResponse(
        {
            "app_name": settings.BIZSUITE_APP_NAME,
            "app_title": app_title,
            "company_name": company_name,
            "version": settings.BIZSUITE_APP_VERSION,
        }
    )


@require_GET
def setup_status(request):
    return JsonResponse({"initialized": setup_completed()})


@csrf_exempt
@require_POST
def complete_setup(request):
    if setup_completed():
        return JsonResponse(
            {"detail": "BizSuite has already been initialized."},
            status=400,
        )

    company_name = request.POST.get("company_name", "").strip()
    app_title = request.POST.get("app_title", "").strip()
    password = request.POST.get("password", "")
    confirm_password = request.POST.get("confirm_password", "")

    if request.content_type.startswith("application/json"):
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            payload = {}
        company_name = str(payload.get("company_name", "")).strip()
        app_title = str(payload.get("app_title", "")).strip()
        password = str(payload.get("password", ""))
        confirm_password = str(payload.get("confirm_password", ""))

    if not company_name:
        return JsonResponse({"detail": "请输入公司名称。"}, status=400)
    if not password:
        return JsonResponse({"detail": "请输入 admin 新密码。"}, status=400)
    if password != confirm_password:
        return JsonResponse({"detail": "两次输入的密码不一致。"}, status=400)
    if len(password) < 6:
        return JsonResponse({"detail": "密码至少 6 位。"}, status=400)

    User = get_user_model()
    admin, _ = User.objects.get_or_create(
        username="admin",
        defaults={"is_staff": True, "is_superuser": True, "is_active": True},
    )
    admin.is_staff = True
    admin.is_superuser = True
    admin.is_active = True
    admin.set_password(password)
    admin.save(update_fields=["password", "is_staff", "is_superuser", "is_active"])

    set_setting(COMPANY_NAME_KEY, company_name)
    set_setting(APP_TITLE_KEY, app_title or settings.BIZSUITE_APP_TITLE)
    set_setting(SETUP_COMPLETED_KEY, "1")

    login(request, admin)
    return JsonResponse({"detail": "ok"})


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
        return JsonResponse(
            {"backup": backup_payload(record), "detail": str(exc)},
            status=500,
        )
