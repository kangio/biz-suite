from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0007_businessdocument_delivery_person_and_handler"),
        ("finance", "0002_paymentrecord_customer_paymentrecord_supplier"),
        ("partners", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="InvoiceRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("invoice_no", models.CharField(max_length=64, unique=True, verbose_name="发票号")),
                ("invoice_date", models.DateField(verbose_name="开票日期")),
                ("partner_code", models.CharField(blank=True, max_length=64, verbose_name="客户编码")),
                ("partner_name", models.CharField(max_length=255, verbose_name="客户名称")),
                ("invoice_type", models.CharField(blank=True, max_length=64, verbose_name="发票类型")),
                ("amount", models.DecimalField(decimal_places=2, max_digits=14, verbose_name="开票金额")),
                (
                    "status",
                    models.CharField(
                        choices=[("pending", "待开票"), ("issued", "已开票"), ("void", "已作废")],
                        default="issued",
                        max_length=16,
                        verbose_name="开票状态",
                    ),
                ),
                ("remark", models.TextField(blank=True, verbose_name="备注")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
                (
                    "business_document",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="documents.businessdocument",
                        verbose_name="销售单据",
                    ),
                ),
                (
                    "customer",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        to="partners.customer",
                        verbose_name="客户",
                    ),
                ),
            ],
            options={
                "verbose_name": "开票记录",
                "verbose_name_plural": "开票记录",
                "ordering": ["-invoice_date", "-id"],
            },
        ),
    ]
