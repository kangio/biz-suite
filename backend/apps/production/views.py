from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import ProductionWageRecord
from .serializers import ProductionWageRecordSerializer


class ProductionWageRecordViewSet(ModelViewSet):
    queryset = ProductionWageRecord.objects.select_related("employee").all()
    serializer_class = ProductionWageRecordSerializer
    permission_classes = [AllowAny]

