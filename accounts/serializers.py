from __future__ import annotations

from rest_framework import serializers
from institutions.models import Institution
from .models import AppUser, UserRole, UserStatus
from .tokens import ROLE_HOME


class AppUserPublicSerializer(serializers.ModelSerializer):
    """Safe user representation excluding password_hash."""

    institution_id = serializers.UUIDField(read_only=True, allow_null=True)
    home = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = [
            "id",
            "email",
            "name",
            "role",
            "institution_id",
            "preferences",
            "status",
            "created_at",
            "home",
        ]
        read_only_fields = fields

    def get_home(self, obj: AppUser) -> str:
        return ROLE_HOME.get(obj.role, "/mainpage")


class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=False, allow_blank=True)
    email = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        raw_id = (attrs.get("identifier") or attrs.get("email") or "").strip()
        if not raw_id:
            raise serializers.ValidationError({"identifier": "Email or username is required."})
        attrs["resolved_identifier"] = raw_id
        return attrs


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    name = serializers.CharField(max_length=255)
    password = serializers.CharField(write_only=True, min_length=8, trim_whitespace=False)
    role = serializers.ChoiceField(choices=UserRole.choices, default=UserRole.STUDENT)
    institution_id = serializers.UUIDField(required=False, allow_null=True)
    preferences = serializers.JSONField(required=False, default=dict)

    def validate_email(self, value: str) -> str:
        clean = value.strip().lower()
        if AppUser.objects.filter(email__iexact=clean).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return clean

    def validate_institution_id(self, value):
        if value is not None and not Institution.objects.filter(id=value).exists():
            raise serializers.ValidationError("Institution not found.")
        return value

    def validate_preferences(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Preferences must be a JSON object.")
        return {
            "streams": value.get("streams", []) if isinstance(value.get("streams"), list) else [],
            "exams": value.get("exams", []) if isinstance(value.get("exams"), list) else [],
            **{k: v for k, v in value.items() if k not in {"streams", "exams"}},
        }


class MeUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False)
    preferences = serializers.JSONField(required=False)

    def validate_preferences(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Preferences must be a JSON object.")
        return value


class AdminUserUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False)
    role = serializers.ChoiceField(choices=UserRole.choices, required=False)
    status = serializers.ChoiceField(choices=UserStatus.choices, required=False)
    institution_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_institution_id(self, value):
        if value is not None and not Institution.objects.filter(id=value).exists():
            raise serializers.ValidationError("Institution not found.")
        return value
