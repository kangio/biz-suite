from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Employee",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("code", models.CharField(max_length=64, unique=True, verbose_name="Code")),
                ("name", models.CharField(max_length=255, verbose_name="Employee Name")),
                ("phone", models.CharField(blank=True, max_length=128, verbose_name="Phone")),
                (
                    "position",
                    models.CharField(blank=True, max_length=128, verbose_name="Position"),
                ),
                (
                    "department",
                    models.CharField(blank=True, max_length=128, verbose_name="Department"),
                ),
                ("remark", models.TextField(blank=True, verbose_name="Remark")),
                (
                    "source_file",
                    models.CharField(blank=True, max_length=255, verbose_name="Source File"),
                ),
                (
                    "source_sheet",
                    models.CharField(blank=True, max_length=128, verbose_name="Source Sheet"),
                ),
                (
                    "source_row",
                    models.PositiveIntegerField(blank=True, null=True, verbose_name="Source Row"),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, verbose_name="Created At"),
                ),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True, verbose_name="Updated At"),
                ),
            ],
            options={
                "verbose_name": "Employee",
                "verbose_name_plural": "Employees",
                "ordering": ["code"],
            },
        ),
        migrations.CreateModel(
            name="Warehouse",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("code", models.CharField(max_length=64, unique=True, verbose_name="Code")),
                (
                    "name",
                    models.CharField(max_length=255, verbose_name="Warehouse Name"),
                ),
                (
                    "contact_name",
                    models.CharField(blank=True, max_length=128, verbose_name="Contact"),
                ),
                ("phone", models.CharField(blank=True, max_length=128, verbose_name="Phone")),
                ("address", models.CharField(blank=True, max_length=255, verbose_name="Address")),
                ("remark", models.TextField(blank=True, verbose_name="Remark")),
                (
                    "source_file",
                    models.CharField(blank=True, max_length=255, verbose_name="Source File"),
                ),
                (
                    "source_sheet",
                    models.CharField(blank=True, max_length=128, verbose_name="Source Sheet"),
                ),
                (
                    "source_row",
                    models.PositiveIntegerField(blank=True, null=True, verbose_name="Source Row"),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, verbose_name="Created At"),
                ),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True, verbose_name="Updated At"),
                ),
            ],
            options={
                "verbose_name": "Warehouse",
                "verbose_name_plural": "Warehouses",
                "ordering": ["code"],
            },
        ),
    ]
