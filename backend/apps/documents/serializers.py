from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import BusinessDocument, BusinessDocumentLine


class BusinessDocumentLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessDocumentLine
        fields = [
            "id",
            "line_no",
            "warehouse",
            "business_type",
            "item",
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
            "customer",
            "supplier",
            "partner_code",
            "partner_name",
            "contact_name",
            "phone",
            "address",
            "shipping_method",
            "delivery_person",
            "handler",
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
        extra_kwargs = {"document_no": {"required": False}}

    def validate(self, attrs):
        attrs["delivery_person"] = attrs.get("delivery_person") or ""
        attrs["handler"] = attrs.get("handler") or ""

        document_type = attrs.get("document_type")
        if self.instance and document_type is None:
            document_type = self.instance.document_type

        customer = attrs.get("customer")
        supplier = attrs.get("supplier")
        if self.instance:
            customer = customer if "customer" in attrs else self.instance.customer
            supplier = supplier if "supplier" in attrs else self.instance.supplier

        supplier_types = {
            BusinessDocument.DocumentType.RAW_PURCHASE_IN,
            BusinessDocument.DocumentType.FINISHED_PRODUCTION_IN,
        }
        customer_types = {
            BusinessDocument.DocumentType.RAW_SALE_OUT,
            BusinessDocument.DocumentType.FINISHED_SALE_OUT,
        }
        raw_item_types = {
            BusinessDocument.DocumentType.RAW_PURCHASE_IN,
            BusinessDocument.DocumentType.RAW_SALE_OUT,
        }

        if document_type in supplier_types:
            if not supplier:
                raise serializers.ValidationError(
                    {"supplier": "请选择基础信息里的供应商"}
                )
            if customer:
                raise serializers.ValidationError(
                    {"customer": "采购类单据不能选择客户"}
                )
            attrs.update(
                {
                    "partner_code": supplier.code,
                    "partner_name": supplier.name,
                    "contact_name": supplier.contact_name,
                    "phone": supplier.phone,
                    "address": supplier.address,
                }
            )
        elif document_type in customer_types:
            if not customer:
                raise serializers.ValidationError(
                    {"customer": "请选择基础信息里的客户"}
                )
            if supplier:
                raise serializers.ValidationError(
                    {"supplier": "销售类单据不能选择供应商"}
                )
            attrs.update(
                {
                    "partner_code": customer.code,
                    "partner_name": customer.name,
                    "contact_name": customer.contact_name,
                    "phone": customer.phone,
                    "address": customer.address,
                }
            )

        expected_item_type = (
            "raw_material" if document_type in raw_item_types else "finished_good"
        )
        for line_data in attrs.get("lines", []):
            line_no = line_data.get("line_no") or 1
            item = line_data.get("item")
            if not item:
                raise serializers.ValidationError(
                    {"lines": "明细行必须选择基础信息里的货品"}
                )
            if item.item_type != expected_item_type:
                raise serializers.ValidationError(
                    {"lines": "明细货品类型与单据类型不匹配"}
                )
            if line_data.get("unit_price", 0) <= 0:
                raise serializers.ValidationError(
                    {"lines": f"第 {line_no} 行单价必须大于 0"}
                )
            if line_data.get("quantity", 0) <= 0:
                raise serializers.ValidationError(
                    {"lines": f"第 {line_no} 行数量必须大于 0"}
                )
            if line_data.get("discount_rate", 0) <= 0:
                raise serializers.ValidationError(
                    {"lines": f"第 {line_no} 行折扣必须大于 0"}
                )
            if line_data.get("discount_rate", 0) > 1:
                raise serializers.ValidationError(
                    {"lines": f"第 {line_no} 行折扣不能超过 1"}
                )

        return attrs

    def _normalize_line_data(self, line_data):
        item = line_data.get("item")
        if item:
            line_data.update(
                {
                    "item_code": item.code,
                    "item_name": item.name,
                    "spec": item.spec,
                    "unit": item.unit,
                }
            )
        return line_data

    def create(self, validated_data):
        partner = validated_data.get("customer") or validated_data.get("supplier")
        prefix = f"{partner.code}-{validated_data['document_date'].year}-"
        validated_data["document_no"] = next_sequential_code(
            BusinessDocument,
            prefix,
            width=3,
            field_name="document_no",
        )
        lines_data = validated_data.pop("lines", [])
        document = BusinessDocument.objects.create(**validated_data)
        for index, line_data in enumerate(lines_data, start=1):
            line_data = self._normalize_line_data(line_data)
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
                line_data = self._normalize_line_data(line_data)
                line_defaults = {
                    key: value for key, value in line_data.items() if key != "line_no"
                }
                BusinessDocumentLine.objects.create(
                    document=instance,
                    line_no=line_data.get("line_no") or index,
                    **line_defaults,
                )
        return instance
