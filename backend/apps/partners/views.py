
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import Customer, Supplier
from .serializers import CustomerSerializer, SupplierSerializer


class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.order_by("code", "id")
    serializer_class = CustomerSerializer
    permission_classes = [AllowAny]


class SupplierViewSet(ModelViewSet):
    queryset = Supplier.objects.order_by("code", "id")
    serializer_class = SupplierSerializer
    permission_classes = [AllowAny]
