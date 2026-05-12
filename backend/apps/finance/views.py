
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import PaymentRecord
from .serializers import PaymentRecordSerializer


class PaymentRecordViewSet(ModelViewSet):
    queryset = PaymentRecord.objects.all()
    serializer_class = PaymentRecordSerializer
    permission_classes = [AllowAny]
