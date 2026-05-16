from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth import get_user_model
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet

from .serializers import UserAccountSerializer


def user_payload(user):
    return {
        "id": user.id,
        "username": user.get_username(),
        "is_staff": user.is_staff,
    }


@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username", "")
    password = request.data.get("password", "")
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({"detail": "用户名或密码错误"}, status=400)

    login(request, user)
    return Response(user_payload(user))


@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def logout_view(request):
    logout(request)
    return Response({"detail": "ok"})


@api_view(["GET"])
def current_user(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"detail": "未登录"}, status=401)
    return Response(user_payload(user))


@api_view(["POST"])
def change_password(request):
    old_password = request.data.get("old_password", "")
    new_password = request.data.get("new_password", "")
    confirm_password = request.data.get("confirm_password", "")

    if not request.user.check_password(old_password):
        return Response({"detail": "原密码不正确"}, status=status.HTTP_400_BAD_REQUEST)
    if not new_password:
        return Response({"detail": "请输入新密码"}, status=status.HTTP_400_BAD_REQUEST)
    if new_password != confirm_password:
        return Response({"detail": "两次输入的新密码不一致"}, status=status.HTTP_400_BAD_REQUEST)
    if len(new_password) < 6:
        return Response({"detail": "新密码至少 6 位"}, status=status.HTTP_400_BAD_REQUEST)

    request.user.set_password(new_password)
    request.user.save(update_fields=["password"])
    update_session_auth_hash(request, request.user)
    return Response({"detail": "ok"})


class UserAccountViewSet(ModelViewSet):
    queryset = get_user_model().objects.order_by("username", "id")
    serializer_class = UserAccountSerializer
    permission_classes = [IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.is_active = False
        user.save(update_fields=["is_active"])
        return Response({"detail": "已停用"})
