from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import Employee, Warehouse


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = "__all__"
        extra_kwargs = {"code": {"required": False}}

    def create(self, validated_data):
        if not validated_data.get("code"):
            validated_data["code"] = next_sequential_code(Warehouse, "WH")
        return super().create(validated_data)


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
        extra_kwargs = {"code": {"required": False}}

    def create(self, validated_data):
        if not validated_data.get("code"):
            validated_data["code"] = next_sequential_code(Employee, "YG")
        return super().create(validated_data)
