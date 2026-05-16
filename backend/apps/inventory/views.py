from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Employee, Warehouse
from .serializers import EmployeeSerializer, WarehouseSerializer


class WarehouseViewSet(ModelViewSet):
    queryset = Warehouse.objects.order_by("code", "id")
    serializer_class = WarehouseSerializer
    permission_classes = [AllowAny]

    delete_protected_message = "存在关联数据，无法删除仓库。"

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {"detail": self.delete_protected_message},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class EmployeeViewSet(ModelViewSet):
    queryset = Employee.objects.order_by("code", "id")
    serializer_class = EmployeeSerializer
    permission_classes = [AllowAny]

    delete_protected_message = "存在关联数据，无法删除员工。"

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {"detail": self.delete_protected_message},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
