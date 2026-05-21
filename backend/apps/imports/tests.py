
import os
import sqlite3
import tempfile
from datetime import date
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import TransactionTestCase

from apps.documents.models import BusinessDocument, BusinessDocumentLine
from apps.finance.models import PaymentRecord
from apps.partners.models import Customer
from apps.products.models import Item

from .models import ImportBatch


class BackupImportTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.user, _ = get_user_model().objects.get_or_create(
            username="admin",
        )
        self.user.set_password("password")
        self.user.save(update_fields=["password"])
        self.client.force_login(self.user)

    def test_import_backup_into_empty_business_database(self):
        source_path = self._build_source_backup()
        self._clear_business_data()

        response = self._post_backup(source_path)

        self.assertEqual(response.status_code, 201, response.content)
        payload = response.json()["batch"]
        self.assertEqual(payload["status"], ImportBatch.Status.SUCCESS)
        self.assertEqual(payload["created_rows"], 5)
        self.assertEqual(Customer.objects.get(code="K001").name, "Source Customer")
        document = BusinessDocument.objects.get(document_no="SO-001")
        self.assertEqual(document.lines.count(), 1)
        self.assertTrue(PaymentRecord.objects.filter(payment_no="RC-001").exists())

    def test_import_backup_upserts_existing_business_data(self):
        source_path = self._build_source_backup()
        customer = Customer.objects.get(code="K001")
        customer.name = "Changed Customer"
        customer.save(update_fields=["name"])
        document = BusinessDocument.objects.get(document_no="SO-001")
        document.total_amount = "88.00"
        document.save(update_fields=["total_amount"])
        document.lines.update(quantity=9, amount="88.00")

        response = self._post_backup(source_path)

        self.assertEqual(response.status_code, 201, response.content)
        payload = response.json()["batch"]
        self.assertGreaterEqual(payload["updated_rows"], 3)
        customer.refresh_from_db()
        document.refresh_from_db()
        line = document.lines.get(line_no=1)
        self.assertEqual(customer.name, "Source Customer")
        self.assertEqual(str(document.total_amount), "100.00")
        self.assertEqual(line.quantity, 2)
        self.assertEqual(str(line.amount), "100.00")

    def _build_source_backup(self):
        customer, _ = Customer.objects.update_or_create(
            code="K001",
            defaults={"name": "Source Customer"},
        )
        item, _ = Item.objects.update_or_create(
            code="CP001",
            defaults={
                "name": "Finished Good",
                "item_type": Item.ItemType.FINISHED_GOOD,
                "unit": "pcs",
                "sale_price": "50.0000",
            },
        )
        document, _ = BusinessDocument.objects.update_or_create(
            document_no="SO-001",
            defaults={
                "document_type": BusinessDocument.DocumentType.FINISHED_SALE_OUT,
                "document_date": date(2026, 5, 1),
                "customer": customer,
                "partner_code": customer.code,
                "partner_name": customer.name,
                "total_amount": "100.00",
            },
        )
        BusinessDocumentLine.objects.update_or_create(
            document=document,
            line_no=1,
            defaults={
                "item": item,
                "item_code": item.code,
                "item_name": item.name,
                "unit": item.unit,
                "unit_price": "50.0000",
                "quantity": 2,
                "amount": "100.00",
            },
        )
        PaymentRecord.objects.update_or_create(
            payment_no="RC-001",
            defaults={
                "payment_type": PaymentRecord.PaymentType.RECEIVE,
                "payment_date": date(2026, 5, 2),
                "customer": customer,
                "partner_code": customer.code,
                "partner_name": customer.name,
                "amount": "100.00",
            },
        )

        connection.ensure_connection()
        fd, raw_path = tempfile.mkstemp(suffix=".sqlite3")
        os.close(fd)
        with sqlite3.connect(raw_path) as target:
            connection.connection.backup(target)
        return raw_path

    def _clear_business_data(self):
        BusinessDocumentLine.objects.all().delete()
        PaymentRecord.objects.all().delete()
        BusinessDocument.objects.all().delete()
        Item.objects.all().delete()
        Customer.objects.all().delete()

    def _post_backup(self, path):
        data = Path(path).read_bytes()
        uploaded = SimpleUploadedFile(
            "backup.sqlite3",
            data,
            content_type="application/octet-stream",
        )
        return self.client.post("/api/imports/backup/", {"backup_file": uploaded})
