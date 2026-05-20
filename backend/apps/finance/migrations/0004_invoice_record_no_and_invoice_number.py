from django.db import migrations, models


def fill_invoice_record_no(apps, schema_editor):
    InvoiceRecord = apps.get_model("finance", "InvoiceRecord")
    used_record_numbers = set()

    for invoice in InvoiceRecord.objects.select_related("customer").order_by(
        "invoice_date",
        "id",
    ):
        customer_code = invoice.partner_code or (
            invoice.customer.code if invoice.customer_id else "UNKNOWN"
        )
        prefix = f"{customer_code}-{invoice.invoice_date.year}-"
        next_number = 1
        while f"{prefix}{next_number:03d}" in used_record_numbers:
            next_number += 1
        invoice.record_no = f"{prefix}{next_number:03d}"
        if invoice.invoice_type in {"专票", "增值税专用发票", "special"}:
            invoice.invoice_type = "special"
        else:
            invoice.invoice_type = "normal"
        used_record_numbers.add(invoice.record_no)
        invoice.save(update_fields=["record_no", "invoice_type"])


class Migration(migrations.Migration):
    dependencies = [
        ("finance", "0003_invoicerecord"),
    ]

    operations = [
        migrations.AddField(
            model_name="invoicerecord",
            name="record_no",
            field=models.CharField(
                blank=True,
                max_length=64,
                null=True,
                verbose_name="编号",
            ),
        ),
        migrations.AlterField(
            model_name="invoicerecord",
            name="invoice_no",
            field=models.CharField(blank=True, max_length=64, verbose_name="发票号码"),
        ),
        migrations.AlterField(
            model_name="invoicerecord",
            name="invoice_type",
            field=models.CharField(
                choices=[("normal", "普票"), ("special", "专票")],
                default="normal",
                max_length=16,
                verbose_name="发票类型",
            ),
        ),
        migrations.RunPython(fill_invoice_record_no, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="invoicerecord",
            name="record_no",
            field=models.CharField(max_length=64, unique=True, verbose_name="编号"),
        ),
    ]
