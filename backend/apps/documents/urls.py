from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BusinessDocumentViewSet

router = DefaultRouter()
router.register("business-documents", BusinessDocumentViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
