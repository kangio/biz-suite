from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0007_businessdocument_delivery_person_and_handler"),
    ]

    operations = [
        migrations.AlterField(
            model_name="businessdocument",
            name="delivery_person",
            field=models.CharField(
                blank=True,
                default="",
                max_length=128,
                verbose_name="Delivery Person",
            ),
        ),
        migrations.AlterField(
            model_name="businessdocument",
            name="handler",
            field=models.CharField(
                blank=True,
                default="",
                max_length=128,
                verbose_name="Handler",
            ),
        ),
    ]
