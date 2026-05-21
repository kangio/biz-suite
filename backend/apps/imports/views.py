
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .backup_importer import import_backup_sqlite


def import_batch_payload(batch):
    return {
        "id": batch.id,
        "source_type": batch.source_type,
        "source_file": batch.source_file,
        "import_mode": batch.import_mode,
        "status": batch.status,
        "total_rows": batch.total_rows,
        "created_rows": batch.created_rows,
        "updated_rows": batch.updated_rows,
        "skipped_rows": batch.skipped_rows,
        "error_rows": batch.error_rows,
        "snapshot_path": batch.snapshot_path,
        "summary": batch.summary,
        "error_message": batch.error_message,
        "started_at": batch.started_at.isoformat(),
        "completed_at": batch.completed_at.isoformat() if batch.completed_at else None,
    }


@csrf_exempt
@require_POST
def import_backup(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"detail": "Please sign in before importing data."},
            status=401,
        )

    uploaded_file = request.FILES.get("backup_file")
    if not uploaded_file:
        return JsonResponse(
            {"detail": "Please upload a SQLite backup file."},
            status=400,
        )

    try:
        batch = import_backup_sqlite(uploaded_file, operator=request.user)
    except ValueError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({"detail": str(exc)}, status=500)

    return JsonResponse({"batch": import_batch_payload(batch)}, status=201)
