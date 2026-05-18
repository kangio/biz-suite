import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection
from django.utils import timezone

from apps.system.models import BackupRecord


class Command(BaseCommand):
    help = "Create a timestamped SQLite backup in BIZSUITE_BACKUP_DIR."

    def handle(self, *args, **options):
        backup_root = Path(settings.BACKUP_ROOT)
        db_path = Path(settings.DATABASES["default"]["NAME"])
        backup_root.mkdir(parents=True, exist_ok=True)

        timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S")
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

        try:
            file_path = str(backup_file.relative_to(settings.ROOT_DIR))
        except ValueError:
            file_path = str(backup_file)

        BackupRecord.objects.create(
            backup_type=BackupRecord.BackupType.MANUAL,
            status=BackupRecord.Status.SUCCESS,
            file_path=file_path,
            file_size=backup_file.stat().st_size,
            database_path=str(db_path),
        )

        self.stdout.write(self.style.SUCCESS(str(backup_file)))
