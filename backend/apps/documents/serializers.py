from rest_framework import serializers

from .models import BusinessDocument


class BusinessDocumentSerializer(serializers.ModelSerializer):
    document_type_label = serializers.CharField(
        source="get_document_type_display",
        read_only=True,
    )
    status_label = serializers.CharField(source="get_status_display", read_only=True)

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
            "source_file",
            "source_sheet",
            "source_row",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
