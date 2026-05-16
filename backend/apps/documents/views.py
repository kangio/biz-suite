
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet

from .models import BusinessDocument
from .serializers import BusinessDocumentSerializer


class BusinessDocumentViewSet(ModelViewSet):
    queryset = BusinessDocument.objects.prefetch_related("lines").all()
    serializer_class = BusinessDocumentSerializer
    permission_classes = [AllowAny]
