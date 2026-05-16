from decimal import Decimal

from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import ProductionWageRecord


class ProductionWageRecordSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.name", read_only=True)
    employee_code = serializers.CharField(source="employee.code", read_only=True)

    class Meta:
        model = ProductionWageRecord
        fields = [
            "id",
            "record_no",
            "work_date",
            "employee",
            "employee_code",
            "employee_name",
            "work_content",
            "piece_count",
            "unit_wage",
            "amount",
            "remark",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "amount"]
        extra_kwargs = {"record_no": {"required": False}}

    def _calc_amount(self, validated_data):
        piece_count = Decimal(str(validated_data.get("piece_count") or 0))
        unit_wage = Decimal(str(validated_data.get("unit_wage") or 0))
        return (piece_count * unit_wage).quantize(Decimal("0.01"))

    def create(self, validated_data):
        if not validated_data.get("record_no"):
            validated_data["record_no"] = next_sequential_code(
                ProductionWageRecord,
                "SC",
                width=6,
                field_name="record_no",
            )
        validated_data["amount"] = self._calc_amount(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        instance.amount = self._calc_amount(
            {
                "piece_count": instance.piece_count,
                "unit_wage": instance.unit_wage,
            }
        )
        instance.save(update_fields=["amount"])
        return instance

