from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import EmployeeViewSet, WarehouseViewSet

router = DefaultRouter()
router.register("warehouses", WarehouseViewSet)
router.register("employees", EmployeeViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
