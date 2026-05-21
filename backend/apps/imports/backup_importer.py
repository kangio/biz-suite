import sqlite3
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone

from apps.documents.models import BusinessDocument, BusinessDocumentLine
from apps.finance.models import InvoiceRecord, PaymentRecord
from apps.inventory.models import Employee, Warehouse
from apps.partners.models import Customer, Supplier
from apps.production.models import ProductionWageRecord
from apps.products.models import Item
from apps.system.models import SystemSetting

from .models import ImportBatch, ImportError


@dataclass(frozen=True)
class TablePlan:
    table_name: str
    model: type
    key_field: str
    field_map: dict[str, str]


MASTER_TABLES = [
    TablePlan(
        "partners_customer",
        Customer,
        "code",
        {
            "code": "code",
            "name": "name",
            "contact_name": "contact_name",
            "phone": "phone",
            "address": "address",
            "opening_balance": "opening_balance",
            "remark": "remark",
            "source_file": "source_file",
            "source_sheet": "source_sheet",
            "source_row": "source_row",
        },
    ),
    TablePlan(
        "partners_supplier",
        Supplier,
        "code",
        {
            "code": "code",
            "name": "name",
            "contact_name": "contact_name",
            "phone": "phone",
            "address": "address",
            "opening_balance": "opening_balance",
            "remark": "remark",
            "source_file": "source_file",
            "source_sheet": "source_sheet",
            "source_row": "source_row",
        },
    ),
    TablePlan(
        "products_item",
        Item,
        "code",
        {
            "code": "code",
            "name": "name",
            "spec": "spec",
            "unit": "unit",
            "item_type": "item_type",
            "sale_price": "sale_price",
            "purchase_price": "purchase_price",
            "category": "category",
            "current_qty": "current_qty",
            "stock_warning_qty": "stock_warning_qty",
            "opening_qty": "opening_qty",
            "opening_unit_price": "opening_unit_price",
            "opening_amount": "opening_amount",
            "source_file": "source_file",
            "source_sheet": "source_sheet",
            "source_row": "source_row",
        },
    ),
    TablePlan(
        "inventory_warehouse",
        Warehouse,
        "code",
        {
            "code": "code",
            "name": "name",
            "contact_name": "contact_name",
            "phone": "phone",
            "address": "address",
            "remark": "remark",
            "source_file": "source_file",
            "source_sheet": "source_sheet",
            "source_row": "source_row",
        },
    ),
    TablePlan(
        "inventory_employee",
        Employee,
        "code",
        {
            "code": "code",
            "name": "name",
            "phone": "phone",
            "position": "position",
            "department": "department",
            "remark": "remark",
            "source_file": "source_file",
            "source_sheet": "source_sheet",
            "source_row": "source_row",
        },
    ),
]


def import_backup_sqlite(uploaded_file, operator=None):
    source_path = _save_upload(uploaded_file)
    batch = ImportBatch.objects.create(
        source_file=getattr(uploaded_file, "name", "backup.sqlite3"),
        operator=operator if getattr(operator, "is_authenticated", False) else None,
    )

    try:
        _validate_sqlite_backup(source_path)
        snapshot_path = _create_current_snapshot()
        batch.snapshot_path = snapshot_path
        batch.save(update_fields=["snapshot_path"])

        importer = BackupSQLiteImporter(source_path, batch)
        summary = importer.run()

        batch.status = ImportBatch.Status.SUCCESS
        batch.total_rows = summary["total_rows"]
        batch.created_rows = summary["created_rows"]
        batch.updated_rows = summary["updated_rows"]
        batch.skipped_rows = summary["skipped_rows"]
        batch.error_rows = summary["error_rows"]
        batch.summary = summary["tables"]
        batch.completed_at = timezone.now()
        batch.save()
    except Exception as exc:
        batch.status = ImportBatch.Status.FAILED
        batch.error_message = str(exc)
        batch.completed_at = timezone.now()
        batch.save(update_fields=["status", "error_message", "completed_at"])
        raise
    finally:
        try:
            source_path.unlink(missing_ok=True)
        except PermissionError:
            pass

    return batch


class BackupSQLiteImporter:
    def __init__(self, source_path, batch):
        self.source_path = source_path
        self.batch = batch
        self.source = sqlite3.connect(source_path)
        self.source.row_factory = sqlite3.Row
        self.table_names = self._table_names()
        self.stats = defaultdict(lambda: {"created": 0, "updated": 0, "skipped": 0})
        self.id_maps = defaultdict(dict)

    def run(self):
        try:
            with transaction.atomic():
                for plan in MASTER_TABLES:
                    self._import_natural_key_table(plan)
                self._import_system_settings_if_empty()
                self._import_business_documents()
                self._import_payments()
                self._import_invoices()
                self._import_production_wages()
        finally:
            self.source.close()

        totals = {
            "total_rows": 0,
            "created_rows": 0,
            "updated_rows": 0,
            "skipped_rows": 0,
            "error_rows": self.batch.errors.count(),
            "tables": {},
        }
        for table_name, stats in sorted(self.stats.items()):
            table_total = stats["created"] + stats["updated"] + stats["skipped"]
            totals["tables"][table_name] = {
                "total": table_total,
                **stats,
            }
            totals["total_rows"] += table_total
            totals["created_rows"] += stats["created"]
            totals["updated_rows"] += stats["updated"]
            totals["skipped_rows"] += stats["skipped"]
        return totals

    def _table_names(self):
        rows = self.source.execute(
            "select name from sqlite_master where type = 'table'"
        ).fetchall()
        return {row["name"] for row in rows}

    def _rows(self, table_name):
        if table_name not in self.table_names:
            return []
        return [
            dict(row)
            for row in self.source.execute(f'select * from "{table_name}" order by id')
        ]

    def _import_natural_key_table(self, plan):
        for row in self._rows(plan.table_name):
            source_id = row.get("id")
            key = _clean_text(row.get(plan.key_field))
            if not key:
                self._record_error(plan.table_name, row, "", "missing natural key")
                continue

            defaults = _project_row(row, plan.field_map)
            obj, created = plan.model.objects.update_or_create(
                **{plan.key_field: key},
                defaults=defaults,
            )
            self.id_maps[plan.table_name][source_id] = obj
            self.stats[plan.table_name]["created" if created else "updated"] += 1

    def _import_system_settings_if_empty(self):
        if SystemSetting.objects.exists():
            self.stats["system_systemsetting"]["skipped"] += len(
                self._rows("system_systemsetting")
            )
            return
        for row in self._rows("system_systemsetting"):
            key = _clean_text(row.get("key"))
            if not key:
                self._record_error("system_systemsetting", row, "", "missing key")
                continue
            SystemSetting.objects.update_or_create(
                key=key,
                defaults={"value": row.get("value") or ""},
            )
            self.stats["system_systemsetting"]["created"] += 1

    def _import_business_documents(self):
        for row in self._rows("documents_businessdocument"):
            source_id = row.get("id")
            document_no = _clean_text(row.get("document_no"))
            if not document_no:
                self._record_error(
                    "documents_businessdocument",
                    row,
                    "",
                    "missing document_no",
                )
                continue

            customer = self._customer(row.get("customer_id"))
            supplier = self._supplier(row.get("supplier_id"))
            defaults = _project_row(
                row,
                {
                    "document_type": "document_type",
                    "document_date": "document_date",
                    "partner_code": "partner_code",
                    "partner_name": "partner_name",
                    "contact_name": "contact_name",
                    "phone": "phone",
                    "address": "address",
                    "shipping_method": "shipping_method",
                    "delivery_person": "delivery_person",
                    "handler": "handler",
                    "total_amount": "total_amount",
                    "status": "status",
                    "remark": "remark",
                    "source_file": "source_file",
                    "source_sheet": "source_sheet",
                    "source_row": "source_row",
                },
            )
            defaults.update({"customer": customer, "supplier": supplier})
            document, created = BusinessDocument.objects.update_or_create(
                document_no=document_no,
                defaults=defaults,
            )
            self.id_maps["documents_businessdocument"][source_id] = document
            self.stats["documents_businessdocument"][
                "created" if created else "updated"
            ] += 1
            self._replace_document_lines(document, source_id)

    def _replace_document_lines(self, document, source_document_id):
        source_lines = [
            row
            for row in self._rows("documents_businessdocumentline")
            if row.get("document_id") == source_document_id
        ]
        if not source_lines:
            return

        document.lines.all().delete()
        for row in source_lines:
            item = self._item(row.get("item_id"))
            defaults = _project_row(
                row,
                {
                    "line_no": "line_no",
                    "warehouse": "warehouse",
                    "business_type": "business_type",
                    "item_code": "item_code",
                    "item_name": "item_name",
                    "spec": "spec",
                    "unit": "unit",
                    "unit_price": "unit_price",
                    "quantity": "quantity",
                    "discount_rate": "discount_rate",
                    "amount": "amount",
                    "remark": "remark",
                    "source_row": "source_row",
                },
            )
            BusinessDocumentLine.objects.create(
                document=document,
                item=item,
                **defaults,
            )
            self.stats["documents_businessdocumentline"]["created"] += 1

    def _import_payments(self):
        for row in self._rows("finance_paymentrecord"):
            payment_no = _clean_text(row.get("payment_no"))
            if not payment_no:
                self._record_error(
                    "finance_paymentrecord",
                    row,
                    "",
                    "missing payment_no",
                )
                continue
            defaults = _project_row(
                row,
                {
                    "payment_type": "payment_type",
                    "payment_date": "payment_date",
                    "partner_code": "partner_code",
                    "partner_name": "partner_name",
                    "amount": "amount",
                    "account": "account",
                    "payment_method": "payment_method",
                    "remark": "remark",
                },
            )
            defaults.update(
                {
                    "customer": self._customer(row.get("customer_id")),
                    "supplier": self._supplier(row.get("supplier_id")),
                }
            )
            _, created = PaymentRecord.objects.update_or_create(
                payment_no=payment_no,
                defaults=defaults,
            )
            self.stats["finance_paymentrecord"][
                "created" if created else "updated"
            ] += 1

    def _import_invoices(self):
        for row in self._rows("finance_invoicerecord"):
            record_no = _clean_text(row.get("record_no"))
            if not record_no:
                self._record_error(
                    "finance_invoicerecord",
                    row,
                    "",
                    "missing record_no",
                )
                continue
            defaults = _project_row(
                row,
                {
                    "invoice_no": "invoice_no",
                    "invoice_date": "invoice_date",
                    "partner_code": "partner_code",
                    "partner_name": "partner_name",
                    "invoice_type": "invoice_type",
                    "amount": "amount",
                    "status": "status",
                    "remark": "remark",
                },
            )
            defaults.update(
                {
                    "customer": self._customer(row.get("customer_id")),
                    "business_document": self._document(
                        row.get("business_document_id")
                    ),
                }
            )
            _, created = InvoiceRecord.objects.update_or_create(
                record_no=record_no,
                defaults=defaults,
            )
            self.stats["finance_invoicerecord"][
                "created" if created else "updated"
            ] += 1

    def _import_production_wages(self):
        for row in self._rows("production_productionwagerecord"):
            record_no = _clean_text(row.get("record_no"))
            employee = self._employee(row.get("employee_id"))
            if not record_no or not employee:
                self._record_error(
                    "production_productionwagerecord",
                    row,
                    record_no,
                    "missing record_no or employee",
                )
                continue
            defaults = _project_row(
                row,
                {
                    "work_date": "work_date",
                    "work_content": "work_content",
                    "piece_count": "piece_count",
                    "unit_wage": "unit_wage",
                    "amount": "amount",
                    "remark": "remark",
                },
            )
            defaults["employee"] = employee
            _, created = ProductionWageRecord.objects.update_or_create(
                record_no=record_no,
                defaults=defaults,
            )
            self.stats["production_productionwagerecord"][
                "created" if created else "updated"
            ] += 1

    def _customer(self, source_id):
        return self.id_maps["partners_customer"].get(source_id)

    def _supplier(self, source_id):
        return self.id_maps["partners_supplier"].get(source_id)

    def _item(self, source_id):
        return self.id_maps["products_item"].get(source_id)

    def _employee(self, source_id):
        return self.id_maps["inventory_employee"].get(source_id)

    def _document(self, source_id):
        return self.id_maps["documents_businessdocument"].get(source_id)

    def _record_error(self, table_name, row, natural_key, message):
        ImportError.objects.create(
            batch=self.batch,
            table_name=table_name,
            source_pk=str(row.get("id") or ""),
            natural_key=str(natural_key or ""),
            message=message,
            row_data={key: _json_value(value) for key, value in row.items()},
        )
        self.stats[table_name]["skipped"] += 1


def _save_upload(uploaded_file):
    suffix = Path(getattr(uploaded_file, "name", "")).suffix or ".sqlite3"
    handle, raw_path = tempfile.mkstemp(prefix="bizsuite_import_", suffix=suffix)
    path = Path(raw_path)
    with open(handle, "wb") as target:
        for chunk in uploaded_file.chunks():
            target.write(chunk)
    return path


def _validate_sqlite_backup(path):
    required_tables = {plan.table_name for plan in MASTER_TABLES}
    required_tables.update(
        {
            "documents_businessdocument",
            "documents_businessdocumentline",
            "finance_paymentrecord",
            "finance_invoicerecord",
        }
    )
    try:
        with sqlite3.connect(path) as db:
            quick_check = db.execute("pragma quick_check").fetchone()
            if not quick_check or quick_check[0] != "ok":
                raise ValueError("Uploaded SQLite file failed integrity check.")
            tables = {
                row[0]
                for row in db.execute(
                    "select name from sqlite_master where type = 'table'"
                )
            }
    except sqlite3.Error as exc:
        raise ValueError("Uploaded file is not a readable SQLite backup.") from exc

    missing = sorted(required_tables - tables)
    if missing:
        raise ValueError(f"Backup schema is incomplete: {', '.join(missing)}")


def _create_current_snapshot():
    backup_root = Path(settings.BACKUP_ROOT)
    db_path = Path(settings.DATABASES["default"]["NAME"])
    backup_root.mkdir(parents=True, exist_ok=True)
    timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S_%f")
    snapshot = backup_root / f"before_import_{timestamp}.sqlite3"

    if db_path.exists():
        with sqlite3.connect(db_path) as source:
            with sqlite3.connect(snapshot) as target:
                source.backup(target)
    else:
        connection.ensure_connection()
        with sqlite3.connect(snapshot) as target:
            for statement in connection.connection.iterdump():
                target.execute(statement)
            target.commit()

    try:
        return str(snapshot.relative_to(settings.ROOT_DIR))
    except ValueError:
        return str(snapshot)


def _project_row(row, field_map):
    return {
        target: row.get(source)
        for source, target in field_map.items()
        if source in row and row.get(source) is not None
    }


def _clean_text(value):
    return str(value).strip() if value is not None else ""


def _json_value(value):
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value
