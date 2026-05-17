
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import InvoiceRecord, PaymentRecord
from .serializers import InvoiceRecordSerializer, PaymentRecordSerializer


class PaymentRecordViewSet(ModelViewSet):
    queryset = PaymentRecord.objects.all()
    serializer_class = PaymentRecordSerializer
    permission_classes = [AllowAny]


class InvoiceRecordViewSet(ModelViewSet):
    queryset = InvoiceRecord.objects.select_related("customer", "business_document").all()
    serializer_class = InvoiceRecordSerializer
    permission_classes = [AllowAny]
