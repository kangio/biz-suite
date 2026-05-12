from rest_framework import serializers

from .models import PaymentRecord


class PaymentRecordSerializer(serializers.ModelSerializer):
    payment_type_label = serializers.CharField(
        source="get_payment_type_display",
        read_only=True,
    )

    class Meta:
        model = PaymentRecord
        fields = [
            "id",
            "payment_no",
            "payment_type",
            "payment_type_label",
            "payment_date",
            "partner_code",
            "partner_name",
            "amount",
            "account",
            "payment_method",
            "remark",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
