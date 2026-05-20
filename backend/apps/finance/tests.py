
from datetime import date

from django.test import TestCase

from apps.partners.models import Customer, Supplier

from .models import InvoiceRecord, PaymentRecord


class PaymentNumberingTests(TestCase):
    def test_receive_payment_no_is_generated_when_missing(self):
        customer = Customer.objects.create(code="K001", name="客户")
        response = self.client.post(
            "/api/payments/",
            {
                "payment_type": "receive",
                "payment_date": "2025-05-19",
                "customer": customer.id,
                "amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["payment_no"], "K001-2025-001")
        self.assertTrue(PaymentRecord.objects.filter(payment_no="K001-2025-001").exists())

    def test_pay_payment_no_is_generated_when_missing(self):
        supplier = Supplier.objects.create(code="GY001", name="供应商")
        response = self.client.post(
            "/api/payments/",
            {
                "payment_type": "pay",
                "payment_date": "2025-05-19",
                "supplier": supplier.id,
                "amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["payment_no"], "GY001-2025-001")
        self.assertTrue(
            PaymentRecord.objects.filter(payment_no="GY001-2025-001").exists()
        )

    def test_receive_payment_no_increments_per_customer_and_year_prefix(self):
        customer = Customer.objects.create(code="K001", name="客户")
        PaymentRecord.objects.create(
            payment_no="K001-2025-001",
            payment_type=PaymentRecord.PaymentType.RECEIVE,
            payment_date=date(2025, 5, 1),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            amount="100.00",
        )

        response = self.client.post(
            "/api/payments/",
            {
                "payment_type": "receive",
                "payment_date": "2025-05-19",
                "customer": customer.id,
                "amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["payment_no"], "K001-2025-002")


class InvoiceRecordTests(TestCase):
    def test_record_no_is_generated_from_customer_and_year_when_missing(self):
        customer = Customer.objects.create(code="K001", name="客户")
        response = self.client.post(
            "/api/invoices/",
            {
                "invoice_date": "2025-05-19",
                "customer": customer.id,
                "invoice_type": "normal",
                "amount": "100.00",
                "status": "issued",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["record_no"], "K001-2025-001")
        self.assertEqual(response.json()["invoice_no"], "")
        self.assertTrue(InvoiceRecord.objects.filter(record_no="K001-2025-001").exists())

    def test_record_no_increments_per_customer_and_year_prefix(self):
        customer = Customer.objects.create(code="K001", name="客户")
        InvoiceRecord.objects.create(
            record_no="K001-2025-001",
            invoice_no="",
            invoice_date=date(2025, 5, 1),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            invoice_type=InvoiceRecord.InvoiceType.NORMAL,
            amount="100.00",
            status=InvoiceRecord.InvoiceStatus.ISSUED,
        )

        response = self.client.post(
            "/api/invoices/",
            {
                "invoice_date": "2025-05-19",
                "customer": customer.id,
                "invoice_type": "special",
                "invoice_no": "12345678",
                "amount": "100.00",
                "status": "issued",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["record_no"], "K001-2025-002")
        self.assertEqual(response.json()["invoice_no"], "12345678")
