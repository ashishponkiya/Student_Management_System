"""Serializers for accounts and auth API."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

from apps.accounts.services import create_user, update_user_role

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Public/admin representation of a User."""

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserCreateSerializer(serializers.ModelSerializer):
    """Admin serializer for creating users with explicit roles."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "password",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        return create_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    """Admin serializer for updating users including role changes."""

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
        ]

    def update(self, instance, validated_data):
        new_role = validated_data.pop("role", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if new_role and new_role != instance.role:
            request = self.context.get("request")
            actor = request.user if request else None
            instance = update_user_role(user=instance, role=new_role, actor=actor)
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    """Self-registration serializer (always assigns STUDENT role)."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        return create_user(role=User.Role.STUDENT, **validated_data)
