from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import Customer, Supplier


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"
        extra_kwargs = {"code": {"required": False}}

    def create(self, validated_data):
        validated_data["code"] = validated_data.get("code") or next_sequential_code(
            Customer,
            "K",
        )
        return super().create(validated_data)


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"
        extra_kwargs = {"code": {"required": False}}

    def create(self, validated_data):
        validated_data["code"] = validated_data.get("code") or next_sequential_code(
            Supplier,
            "GY",
        )
        return super().create(validated_data)
