from rest_framework import serializers

from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    item_type_label = serializers.CharField(
        source="get_item_type_display",
        read_only=True,
    )

    class Meta:
        model = Item
        fields = "__all__"
