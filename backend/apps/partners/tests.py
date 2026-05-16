
from django.test import TestCase

from .models import Customer, Supplier


class PartnerNumberingTests(TestCase):
    def test_customer_code_is_generated_when_missing(self):
        response = self.client.post(
            "/api/customers/",
            {"name": "新客户"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["code"], "K001")
        self.assertTrue(Customer.objects.filter(code="K001").exists())

    def test_supplier_code_is_generated_when_missing(self):
        response = self.client.post(
            "/api/suppliers/",
            {"name": "新供应商"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["code"], "GY001")
        self.assertTrue(Supplier.objects.filter(code="GY001").exists())
