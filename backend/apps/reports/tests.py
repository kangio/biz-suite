
from datetime import date

from django.test import TestCase

from apps.documents.models import BusinessDocument, BusinessDocumentLine
from apps.finance.models import InvoiceRecord, PaymentRecord
from apps.partners.models import Customer, Supplier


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
        customer = Customer.objects.create(
            code="K001",
            name="客户",
            opening_balance="30.00",
        )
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
        self.assertEqual(data["summary"]["opening_balance"], "30.00")
        self.assertEqual(data["summary"]["period_sales"], "200.00")
        self.assertEqual(data["summary"]["period_invoice"], "200.00")
        self.assertEqual(data["summary"]["period_receipt"], "50.00")
        self.assertEqual(data["summary"]["ending_balance"], "180.00")
        self.assertEqual(
            [row["business_type"] for row in data["rows"]],
            ["期初结余", "销售", "开票", "收款"],
        )
        self.assertNotIn("999.00", [row["credit_amount"] for row in data["rows"]])

    def test_customer_reconciliation_without_dates_starts_with_initial_balance(self):
        customer = Customer.objects.create(
            code="K001",
            name="客户",
            opening_balance="30.00",
        )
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
            unit_price="100.00",
            quantity=2,
            amount="200.00",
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

        response = self.client.get(
            "/api/reports/customer-reconciliation/",
            {"customer_id": customer.id},
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["rows"][0]["business_type"], "期初结余")
        self.assertEqual(data["rows"][0]["date"], "2026-05-02")
        self.assertEqual(data["rows"][0]["balance"], "30.00")
        self.assertEqual(data["summary"]["opening_balance"], "30.00")
        self.assertEqual(data["summary"]["ending_balance"], "180.00")

    def test_customer_reconciliation_without_dates_keeps_empty_initial_date_without_rows(self):
        customer = Customer.objects.create(
            code="K001",
            name="客户",
            opening_balance="30.00",
        )

        response = self.client.get(
            "/api/reports/customer-reconciliation/",
            {"customer_id": customer.id},
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["rows"][0]["business_type"], "期初结余")
        self.assertEqual(data["rows"][0]["date"], "")
        self.assertEqual(data["rows"][0]["balance"], "30.00")

    def test_customer_reconciliation_can_use_invoice_basis(self):
        customer = Customer.objects.create(
            code="K001",
            name="客户",
            opening_balance="30.00",
        )
        document = BusinessDocument.objects.create(
            document_no="XS001",
            document_type=BusinessDocument.DocumentType.FINISHED_SALE_OUT,
            document_date=date(2026, 5, 2),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            total_amount="300.00",
        )
        BusinessDocumentLine.objects.create(
            document=document,
            line_no=1,
            item_name="成品A",
            unit_price="100.00",
            quantity=3,
            amount="300.00",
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

        response = self.client.get(
            "/api/reports/customer-reconciliation/",
            {
                "customer_id": customer.id,
                "basis": "invoice",
            },
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        sales_row = data["rows"][1]
        invoice_row = data["rows"][2]
        self.assertEqual(sales_row["business_type"], "销售")
        self.assertEqual(sales_row["debit_amount"], "")
        self.assertEqual(sales_row["direction"], "平")
        self.assertEqual(sales_row["balance"], "30.00")
        self.assertEqual(invoice_row["business_type"], "开票")
        self.assertEqual(invoice_row["debit_amount"], "200.00")
        self.assertEqual(invoice_row["invoice_amount"], "200.00")
        self.assertEqual(invoice_row["direction"], "借")
        self.assertEqual(invoice_row["balance"], "230.00")
        self.assertEqual(data["summary"]["ending_balance"], "180.00")

    def test_customer_reconciliation_delivery_basis_is_default(self):
        customer = Customer.objects.create(
            code="K001",
            name="客户",
            opening_balance="30.00",
        )
        document = BusinessDocument.objects.create(
            document_no="XS001",
            document_type=BusinessDocument.DocumentType.FINISHED_SALE_OUT,
            document_date=date(2026, 5, 2),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            total_amount="300.00",
        )
        BusinessDocumentLine.objects.create(
            document=document,
            line_no=1,
            item_name="成品A",
            unit_price="100.00",
            quantity=3,
            amount="300.00",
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

        response = self.client.get(
            "/api/reports/customer-reconciliation/",
            {"customer_id": customer.id},
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        sales_row = data["rows"][1]
        invoice_row = data["rows"][2]
        self.assertEqual(sales_row["debit_amount"], "300.00")
        self.assertEqual(sales_row["direction"], "借")
        self.assertEqual(sales_row["balance"], "330.00")
        self.assertEqual(invoice_row["debit_amount"], "")
        self.assertEqual(invoice_row["direction"], "平")
        self.assertEqual(invoice_row["balance"], "330.00")
        self.assertEqual(data["summary"]["ending_balance"], "280.00")


class SupplierReconciliationTests(TestCase):
    def test_supplier_reconciliation_requires_supplier_id(self):
        supplier = Supplier.objects.create(code="GY001", name="供应商")
        PaymentRecord.objects.create(
            payment_no="GY001-2026-001",
            payment_type=PaymentRecord.PaymentType.PAY,
            payment_date=date(2026, 5, 4),
            supplier=supplier,
            partner_code=supplier.code,
            partner_name=supplier.name,
            amount="50.00",
        )

        response = self.client.get("/api/reports/supplier-reconciliation/")

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["rows"], [])
        self.assertEqual(data["summary"]["period_receipt"], "0.00")

    def test_supplier_reconciliation_merges_purchase_and_payment(self):
        supplier = Supplier.objects.create(
            code="GY001",
            name="供应商",
            opening_balance="30.00",
        )
        other_supplier = Supplier.objects.create(code="GY002", name="其他供应商")
        document = BusinessDocument.objects.create(
            document_no="CG001",
            document_type=BusinessDocument.DocumentType.RAW_PURCHASE_IN,
            document_date=date(2026, 5, 2),
            supplier=supplier,
            partner_code=supplier.code,
            partner_name=supplier.name,
            total_amount="200.00",
        )
        BusinessDocumentLine.objects.create(
            document=document,
            line_no=1,
            item_name="原料A",
            spec="20kg",
            unit="袋",
            unit_price="100.00",
            quantity=2,
            discount_rate="1",
            amount="200.00",
        )
        PaymentRecord.objects.create(
            payment_no="FK001",
            payment_type=PaymentRecord.PaymentType.PAY,
            payment_date=date(2026, 5, 4),
            supplier=supplier,
            partner_code=supplier.code,
            partner_name=supplier.name,
            amount="50.00",
        )
        PaymentRecord.objects.create(
            payment_no="GY002-2026-001",
            payment_type=PaymentRecord.PaymentType.PAY,
            payment_date=date(2026, 5, 4),
            supplier=other_supplier,
            partner_code=other_supplier.code,
            partner_name=other_supplier.name,
            amount="999.00",
        )

        response = self.client.get(
            "/api/reports/supplier-reconciliation/",
            {
                "supplier_id": supplier.id,
                "start_date": "2026-05-01",
                "end_date": "2026-05-31",
            },
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["summary"]["opening_balance"], "30.00")
        self.assertEqual(data["summary"]["period_sales"], "200.00")
        self.assertEqual(data["summary"]["period_receipt"], "50.00")
        self.assertEqual(data["summary"]["ending_balance"], "180.00")
        self.assertEqual(
            [row["business_type"] for row in data["rows"]],
            ["期初结余", "采购", "付款"],
        )
        self.assertNotIn("999.00", [row["credit_amount"] for row in data["rows"]])
