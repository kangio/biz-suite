from django.contrib.auth import get_user_model
from rest_framework import serializers


class UserAccountSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        allow_blank=True,
        required=False,
        trim_whitespace=False,
        write_only=True,
    )

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "password",
            "is_staff",
            "is_active",
            "date_joined",
            "last_login",
        ]
        read_only_fields = ["id", "date_joined", "last_login"]

    def create(self, validated_data):
        password = validated_data.pop("password", "")
        user = self.Meta.model(**validated_data)
        user.set_password(password or None)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        instance = super().update(instance, validated_data)
        if password:
            instance.set_password(password)
            instance.save(update_fields=["password"])
        return instance

