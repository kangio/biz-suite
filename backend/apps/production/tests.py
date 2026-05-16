from datetime import date

from django.test import TestCase

from apps.inventory.models import Employee
from .models import ProductionWageRecord


class ProductionWageRecordTests(TestCase):
    def test_record_no_and_amount_are_generated(self):
        employee = Employee.objects.create(code="YG001", name="员工A")

        response = self.client.post(
            "/api/production-wage-records/",
            {
                "work_date": date.today().isoformat(),
                "employee": employee.id,
                "work_content": "包装",
                "piece_count": 12,
                "unit_wage": "3.50",
                "remark": "白班",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertTrue(payload["record_no"].startswith("SC"))
        self.assertEqual(payload["amount"], "42.00")
        self.assertTrue(
            ProductionWageRecord.objects.filter(record_no=payload["record_no"]).exists()
        )

