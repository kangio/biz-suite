from rest_framework import serializers

from .models import BusinessDocument, BusinessDocumentLine


class BusinessDocumentLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessDocumentLine
        fields = [
            "id",
            "line_no",
            "warehouse",
            "business_type",
            "item_code",
            "item_name",
            "spec",
            "unit",
            "unit_price",
            "quantity",
            "discount_rate",
            "amount",
            "remark",
            "source_row",
        ]
        read_only_fields = ["id"]


class BusinessDocumentSerializer(serializers.ModelSerializer):
    document_type_label = serializers.CharField(
        source="get_document_type_display",
        read_only=True,
    )
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    lines = BusinessDocumentLineSerializer(many=True, required=False)

    class Meta:
        model = BusinessDocument
        fields = [
            "id",
            "document_no",
            "document_type",
            "document_type_label",
            "document_date",
            "partner_name",
            "total_amount",
            "status",
            "status_label",
            "remark",
            "lines",
            "source_file",
            "source_sheet",
            "source_row",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def create(self, validated_data):
        lines_data = validated_data.pop("lines", [])
        document = BusinessDocument.objects.create(**validated_data)
        for index, line_data in enumerate(lines_data, start=1):
            BusinessDocumentLine.objects.create(
                document=document,
                line_no=line_data.get("line_no") or index,
                **{key: value for key, value in line_data.items() if key != "line_no"},
            )
        return document

    def update(self, instance, validated_data):
        lines_data = validated_data.pop("lines", None)
        instance = super().update(instance, validated_data)
        if lines_data is not None:
            instance.lines.all().delete()
            for index, line_data in enumerate(lines_data, start=1):
                line_defaults = {
                    key: value for key, value in line_data.items() if key != "line_no"
                }
                BusinessDocumentLine.objects.create(
                    document=instance,
                    line_no=line_data.get("line_no") or index,
                    **line_defaults,
                )
        return instance
