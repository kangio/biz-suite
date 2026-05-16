from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("products", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="item",
            name="current_qty",
            field=models.IntegerField(default=0, verbose_name="Current Qty"),
        ),
        migrations.AlterField(
            model_name="item",
            name="stock_warning_qty",
            field=models.IntegerField(default=0, verbose_name="Stock Warning Qty"),
        ),
        migrations.AlterField(
            model_name="item",
            name="opening_qty",
            field=models.IntegerField(default=0, verbose_name="Opening Qty"),
        ),
    ]
