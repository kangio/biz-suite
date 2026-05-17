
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
                "document_date": date.today().isoformat(),
                "customer": customer.id,
                "delivery_person": "张三",
                "handler": "李四",
                "total_amount": "100.00",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["document_no"], "DJ000001")
        self.assertTrue(
            BusinessDocument.objects.filter(document_no="DJ000001").exists()
        )
        document = BusinessDocument.objects.get(document_no="DJ000001")
        self.assertEqual(document.delivery_person, "张三")
        self.assertEqual(document.handler, "李四")
