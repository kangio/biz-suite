
from datetime import date

from django.test import TestCase

from apps.documents.models import BusinessDocument, BusinessDocumentLine
from apps.finance.models import InvoiceRecord, PaymentRecord
from apps.partners.models import Customer


class CustomerReconciliationTests(TestCase):
    def test_customer_reconciliation_requires_customer_id(self):
        customer = Customer.objects.create(code="K001", name="客户")
        PaymentRecord.objects.create(
            payment_no="K001-2026-001",
            payment_type=PaymentRecord.PaymentType.RECEIVE,
            payment_date=date(2026, 5, 4),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            amount="50.00",
        )

        response = self.client.get("/api/reports/customer-reconciliation/")

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["rows"], [])
        self.assertEqual(data["summary"]["period_receipt"], "0.00")

    def test_customer_reconciliation_merges_sales_invoice_and_receipt(self):
        customer = Customer.objects.create(code="K001", name="客户")
        other_customer = Customer.objects.create(code="K002", name="其他客户")
        document = BusinessDocument.objects.create(
            document_no="XS001",
            document_type=BusinessDocument.DocumentType.FINISHED_SALE_OUT,
            document_date=date(2026, 5, 2),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            total_amount="200.00",
        )
        BusinessDocumentLine.objects.create(
            document=document,
            line_no=1,
            item_name="成品A",
            spec="20kg",
            unit="袋",
            unit_price="100.00",
            quantity=2,
            discount_rate="1",
            amount="200.00",
        )
        InvoiceRecord.objects.create(
            record_no="K001-2026-001",
            invoice_no="FP001",
            invoice_date=date(2026, 5, 3),
            customer=customer,
            business_document=document,
            partner_code=customer.code,
            partner_name=customer.name,
            amount="200.00",
            status=InvoiceRecord.InvoiceStatus.ISSUED,
        )
        PaymentRecord.objects.create(
            payment_no="SK001",
            payment_type=PaymentRecord.PaymentType.RECEIVE,
            payment_date=date(2026, 5, 4),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            amount="50.00",
        )
        PaymentRecord.objects.create(
            payment_no="K002-2026-001",
            payment_type=PaymentRecord.PaymentType.RECEIVE,
            payment_date=date(2026, 5, 4),
            customer=other_customer,
            partner_code=other_customer.code,
            partner_name=other_customer.name,
            amount="999.00",
        )

        response = self.client.get(
            "/api/reports/customer-reconciliation/",
            {
                "customer_id": customer.id,
                "start_date": "2026-05-01",
                "end_date": "2026-05-31",
            },
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["summary"]["period_sales"], "200.00")
        self.assertEqual(data["summary"]["period_invoice"], "200.00")
        self.assertEqual(data["summary"]["period_receipt"], "50.00")
        self.assertEqual(data["summary"]["ending_balance"], "150.00")
        self.assertEqual(
            [row["business_type"] for row in data["rows"]],
            ["期初", "销售", "开票", "收款"],
        )
        self.assertNotIn("999.00", [row["credit_amount"] for row in data["rows"]])
