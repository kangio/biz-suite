
from datetime import date

from django.test import TestCase

from apps.partners.models import Customer, Supplier

from .models import PaymentRecord


class PaymentNumberingTests(TestCase):
    def test_receive_payment_no_is_generated_when_missing(self):
        customer = Customer.objects.create(code="K001", name="客户")
        response = self.client.post(
            "/api/payments/",
            {
                "payment_type": "receive",
                "payment_date": date.today().isoformat(),
                "customer": customer.id,
                "amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["payment_no"], "SK000001")
        self.assertTrue(PaymentRecord.objects.filter(payment_no="SK000001").exists())

    def test_pay_payment_no_is_generated_when_missing(self):
        supplier = Supplier.objects.create(code="GY001", name="供应商")
        response = self.client.post(
            "/api/payments/",
            {
                "payment_type": "pay",
                "payment_date": date.today().isoformat(),
                "supplier": supplier.id,
                "amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["payment_no"], "FK000001")
        self.assertTrue(PaymentRecord.objects.filter(payment_no="FK000001").exists())
from datetime import date

from django.test import TestCase

from apps.partners.models import Customer

from .models import InvoiceRecord


class InvoiceRecordTests(TestCase):
    def test_invoice_no_is_generated_when_missing(self):
        customer = Customer.objects.create(code="K001", name="客户")
        response = self.client.post(
            "/api/invoices/",
            {
                "invoice_date": date.today().isoformat(),
                "customer": customer.id,
                "invoice_type": "普票",
                "amount": "100.00",
                "status": "issued",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["invoice_no"], "FP000001")
        self.assertTrue(InvoiceRecord.objects.filter(invoice_no="FP000001").exists())
