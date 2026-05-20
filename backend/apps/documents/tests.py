
from datetime import date

from django.test import TestCase

from apps.partners.models import Customer

from .models import BusinessDocument


class DocumentNumberingTests(TestCase):
    def test_document_no_is_generated_when_missing(self):
        customer = Customer.objects.create(code="K001", name="客户")
        response = self.client.post(
            "/api/business-documents/",
            {
                "document_type": "finished_sale_out",
                "document_date": "2025-05-20",
                "customer": customer.id,
                "delivery_person": "张三",
                "handler": "李四",
                "total_amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["document_no"], "K001-2025-001")
        self.assertTrue(
            BusinessDocument.objects.filter(document_no="K001-2025-001").exists()
        )
        document = BusinessDocument.objects.get(document_no="K001-2025-001")
        self.assertEqual(document.delivery_person, "张三")
        self.assertEqual(document.handler, "李四")

    def test_document_no_ignores_user_input_and_increments_by_partner_year(self):
        customer = Customer.objects.create(code="K001", name="客户")
        BusinessDocument.objects.create(
            document_no="K001-2025-001",
            document_type=BusinessDocument.DocumentType.FINISHED_SALE_OUT,
            document_date=date(2025, 5, 1),
            customer=customer,
            partner_code=customer.code,
            partner_name=customer.name,
            total_amount="100.00",
        )

        response = self.client.post(
            "/api/business-documents/",
            {
                "document_no": "手工单号",
                "document_type": "finished_sale_out",
                "document_date": "2025-05-20",
                "customer": customer.id,
                "total_amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["document_no"], "K001-2025-002")
