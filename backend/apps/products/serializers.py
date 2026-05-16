from rest_framework import serializers

from apps.system.numbering import next_sequential_code

from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    item_type_label = serializers.CharField(
        source="get_item_type_display",
        read_only=True,
    )

    class Meta:
        model = Item
        fields = "__all__"
        extra_kwargs = {"code": {"required": False}}

    def create(self, validated_data):
        if not validated_data.get("code"):
            item_type = validated_data.get("item_type")
            prefix = "YL" if item_type == Item.ItemType.RAW_MATERIAL else "CP"
            validated_data["code"] = next_sequential_code(
                Item,
                prefix,
                filter_kwargs={"item_type": item_type},
            )
        return super().create(validated_data)
