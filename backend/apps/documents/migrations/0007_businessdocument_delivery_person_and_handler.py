from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0006_alter_businessdocumentline_quantity"),
    ]

    operations = [
        migrations.AddField(
            model_name="businessdocument",
            name="delivery_person",
            field=models.CharField(blank=True, max_length=128, verbose_name="Delivery Person"),
        ),
        migrations.AddField(
            model_name="businessdocument",
            name="handler",
            field=models.CharField(blank=True, max_length=128, verbose_name="Handler"),
        ),
    ]
