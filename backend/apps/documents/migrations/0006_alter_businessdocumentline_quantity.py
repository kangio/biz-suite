from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0005_businessdocument_address_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="businessdocumentline",
            name="quantity",
            field=models.IntegerField(default=0, verbose_name="Quantity"),
        ),
    ]
