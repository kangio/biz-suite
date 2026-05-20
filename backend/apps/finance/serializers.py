from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import InvoiceRecord, PaymentRecord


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
            "customer",
            "supplier",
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
        extra_kwargs = {
            "payment_no": {"required": False},
            "partner_code": {"required": False},
            "partner_name": {"required": False},
        }

    def validate(self, attrs):
        payment_type = attrs.get("payment_type")
        if self.instance and payment_type is None:
            payment_type = self.instance.payment_type

        customer = attrs.get("customer")
        supplier = attrs.get("supplier")
        if self.instance:
            customer = customer if "customer" in attrs else self.instance.customer
            supplier = supplier if "supplier" in attrs else self.instance.supplier

        if payment_type == PaymentRecord.PaymentType.RECEIVE:
            if not customer:
                raise serializers.ValidationError(
                    {"customer": "收款必须选择基础信息里的客户"}
                )
            if supplier:
                raise serializers.ValidationError({"supplier": "收款不能选择供应商"})
            attrs.update({"partner_code": customer.code, "partner_name": customer.name})
        elif payment_type == PaymentRecord.PaymentType.PAY:
            if not supplier:
                raise serializers.ValidationError(
                    {"supplier": "付款必须选择基础信息里的供应商"}
                )
            if customer:
                raise serializers.ValidationError({"customer": "付款不能选择客户"})
            attrs.update({"partner_code": supplier.code, "partner_name": supplier.name})

        return attrs

    def create(self, validated_data):
        if not validated_data.get("payment_no"):
            partner = (
                validated_data["customer"]
                if validated_data["payment_type"] == PaymentRecord.PaymentType.RECEIVE
                else validated_data["supplier"]
            )
            prefix = f"{partner.code}-{validated_data['payment_date'].year}-"
            validated_data["payment_no"] = next_sequential_code(
                PaymentRecord,
                prefix,
                width=3,
                filter_kwargs={"payment_type": validated_data["payment_type"]},
                field_name="payment_no",
            )
        return super().create(validated_data)


class InvoiceRecordSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    invoice_type_label = serializers.CharField(
        source="get_invoice_type_display",
        read_only=True,
    )
    business_document_no = serializers.CharField(
        source="business_document.document_no",
        read_only=True,
    )

    class Meta:
        model = InvoiceRecord
        fields = [
            "id",
            "record_no",
            "invoice_no",
            "invoice_date",
            "customer",
            "business_document",
            "business_document_no",
            "partner_code",
            "partner_name",
            "invoice_type",
            "invoice_type_label",
            "amount",
            "status",
            "status_label",
            "remark",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "record_no", "created_at", "updated_at"]
        extra_kwargs = {
            "invoice_no": {"required": False, "allow_blank": True},
            "partner_code": {"required": False},
            "partner_name": {"required": False},
        }

    def validate(self, attrs):
        customer = attrs.get("customer")
        if self.instance and customer is None and "customer" not in attrs:
            customer = self.instance.customer

        if not customer:
            raise serializers.ValidationError({"customer": "请选择基础信息里的客户"})

        attrs.update({"partner_code": customer.code, "partner_name": customer.name})
        return attrs

    def create(self, validated_data):
        if not validated_data.get("record_no"):
            prefix = (
                f"{validated_data['customer'].code}-"
                f"{validated_data['invoice_date'].year}-"
            )
            validated_data["record_no"] = next_sequential_code(
                InvoiceRecord,
                prefix,
                width=3,
                field_name="record_no",
            )
        return super().create(validated_data)
