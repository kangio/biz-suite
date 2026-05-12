from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from apps.documents.models import BusinessDocument


class Command(BaseCommand):
    help = "Seed development documents for local UI testing."

    def handle(self, *args, **options):
        rows = [
            {
                "document_no": "CPXS-20260513-001",
                "document_type": BusinessDocument.DocumentType.FINISHED_SALE_OUT,
                "document_date": date(2026, 5, 13),
                "partner_name": "上海华东客户",
                "total_amount": Decimal("26800.00"),
                "remark": "开发假数据：成品销售",
            },
            {
                "document_no": "CPIK-20260513-001",
                "document_type": BusinessDocument.DocumentType.FINISHED_PRODUCTION_IN,
                "document_date": date(2026, 5, 13),
                "partner_name": "生产入库",
                "total_amount": Decimal("18500.00"),
                "remark": "开发假数据：成品入库",
            },
            {
                "document_no": "YLJH-20260513-001",
                "document_type": BusinessDocument.DocumentType.RAW_PURCHASE_IN,
                "document_date": date(2026, 5, 12),
                "partner_name": "苏州原料供应商",
                "total_amount": Decimal("9200.00"),
                "remark": "开发假数据：原料进货",
            },
            {
                "document_no": "YLXH-20260513-001",
                "document_type": BusinessDocument.DocumentType.RAW_SALE_OUT,
                "document_date": date(2026, 5, 12),
                "partner_name": "生产领用",
                "total_amount": Decimal("4100.00"),
                "remark": "开发假数据：原料消耗",
            },
        ]

        created = 0
        for row in rows:
            _, was_created = BusinessDocument.objects.update_or_create(
                document_no=row["document_no"],
                defaults={**row, "status": BusinessDocument.Status.CONFIRMED},
            )
            created += int(was_created)

        message = f"Seeded {len(rows)} documents, {created} new."
        self.stdout.write(self.style.SUCCESS(message))
