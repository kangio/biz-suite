import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.partners.models import Customer, Supplier
from apps.products.models import Item


def clean(value):
    if value is None:
        return ""
    return str(value).strip()


def decimal_value(value):
    text = clean(value).replace(",", "")
    if not text:
        return Decimal("0")
    try:
        return Decimal(text)
    except InvalidOperation:
        return Decimal("0")


def int_value(value):
    text = clean(value)
    return int(text) if text.isdigit() else None


def quantity_value(value):
    text = clean(value).replace(",", "")
    if not text:
        return 0
    try:
        return int(Decimal(text).to_integral_value(rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError):
        return 0


class Command(BaseCommand):
    help = "Import customers, suppliers, raw materials and finished goods from CSV."

    def add_arguments(self, parser):
        parser.add_argument(
            "--source-dir",
            default=str(settings.ROOT_DIR / "exports_进销存管理_20260512_214038"),
        )

    def handle(self, *args, **options):
        source_dir = Path(options["source_dir"])
        if not source_dir.exists():
            raise SystemExit(f"Source directory not found: {source_dir}")

        customer_count = self.import_customers(source_dir / "19_客户信息.csv")
        supplier_count = self.import_suppliers(source_dir / "18_供应商信息.csv")
        raw_count = self.import_items(
            source_dir / "20_原料代码.csv",
            Item.ItemType.RAW_MATERIAL,
        )
        finished_count = self.import_items(
            source_dir / "21_成品代码.csv",
            Item.ItemType.FINISHED_GOOD,
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Imported master data: "
                f"customers={customer_count}, suppliers={supplier_count}, "
                f"raw_materials={raw_count}, finished_goods={finished_count}"
            )
        )

    def rows(self, path):
        with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            yield from csv.DictReader(csv_file)

    def import_customers(self, path):
        count = 0
        for row in self.rows(path):
            code = clean(row.get("编码"))
            name = clean(row.get("客户名称"))
            if not code or not name:
                continue
            Customer.objects.update_or_create(
                code=code,
                defaults={
                    "name": name,
                    "contact_name": clean(row.get("联系人")),
                    "phone": clean(row.get("联系方式")),
                    "address": clean(row.get("联系地址")),
                    "remark": clean(row.get("备注")),
                    "opening_balance": decimal_value(row.get("期初余额")),
                    "source_file": clean(row.get("__source_file")),
                    "source_sheet": clean(row.get("__sheet_name")),
                    "source_row": int_value(row.get("__source_row")),
                },
            )
            count += 1
        return count

    def import_suppliers(self, path):
        count = 0
        for row in self.rows(path):
            code = clean(row.get("编码"))
            name = clean(row.get("供货商名称"))
            if not code or not name:
                continue
            Supplier.objects.update_or_create(
                code=code,
                defaults={
                    "name": name,
                    "contact_name": clean(row.get("联系人")),
                    "phone": clean(row.get("联系方式")),
                    "address": clean(row.get("联系地址")),
                    "remark": clean(row.get("备注")),
                    "opening_balance": decimal_value(row.get("期初余额")),
                    "source_file": clean(row.get("__source_file")),
                    "source_sheet": clean(row.get("__sheet_name")),
                    "source_row": int_value(row.get("__source_row")),
                },
            )
            count += 1
        return count

    def import_items(self, path, item_type):
        count = 0
        for row in self.rows(path):
            code = clean(row.get("货品编码"))
            name = clean(row.get("货品名称"))
            if not code or not name:
                continue
            Item.objects.update_or_create(
                code=code,
                defaults={
                    "name": name,
                    "spec": clean(row.get("规格/型号")),
                    "unit": clean(row.get("单位")),
                    "item_type": item_type,
                    "sale_price": decimal_value(row.get("售价")),
                    "purchase_price": decimal_value(row.get("进价")),
                    "category": clean(row.get("类别")),
                    "current_qty": quantity_value(row.get("实时库存")),
                    "stock_warning_qty": quantity_value(row.get("库存下限设置")),
                    "opening_qty": quantity_value(row.get("期初数量")),
                    "opening_unit_price": decimal_value(row.get("单价")),
                    "opening_amount": decimal_value(row.get("金额")),
                    "source_file": clean(row.get("__source_file")),
                    "source_sheet": clean(row.get("__sheet_name")),
                    "source_row": int_value(row.get("__source_row")),
                },
            )
            count += 1
        return count
