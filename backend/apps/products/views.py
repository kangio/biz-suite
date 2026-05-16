
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import Item
from .serializers import ItemSerializer


class ItemViewSet(ModelViewSet):
    queryset = Item.objects.order_by("item_type", "code", "id")
    serializer_class = ItemSerializer
    permission_classes = [AllowAny]
