
from django.test import TestCase

from .models import Item


class ItemNumberingTests(TestCase):
    def test_finished_good_code_is_generated_when_missing(self):
        response = self.client.post(
            "/api/items/",
            {"item_type": "finished_good", "name": "成品", "spec": "A", "unit": "个"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["code"], "CP001")
        self.assertTrue(Item.objects.filter(code="CP001").exists())

    def test_raw_material_code_is_generated_when_missing(self):
        response = self.client.post(
            "/api/items/",
            {"item_type": "raw_material", "name": "原料", "spec": "B", "unit": "张"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["code"], "YL001")
        self.assertTrue(Item.objects.filter(code="YL001").exists())
