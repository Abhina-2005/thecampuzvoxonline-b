from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
import hmac
import re
import uuid
from django.conf import settings
from django.db import models
from rest_framework.permissions import BasePermission
from accounts.models import AppUser, UserStatus

_CAMEL_RE = re.compile(r"([a-z0-9])([A-Z])")


def to_camel(name: str) -> str:
    parts = name.split("_")
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:] if p)


def to_snake(name: str) -> str:
    return _CAMEL_RE.sub(r"\1_\2", name).lower()


def serialize_value(val):
    if isinstance(val, uuid.UUID):
        return str(val)
    if isinstance(val, Decimal):
        return float(val)
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, list):
        return [serialize_value(v) for v in val]
    if isinstance(val, dict):
        return {k: serialize_value(v) for k, v in val.items()}
    return val


def instance_to_camel(obj: models.Model, exclude: set[str] | None = None) -> dict:
    """Serialize any Django model instance into a camelCase dict matching Next.js TS types."""
    out: dict = {}
    excluded = exclude or set()
    for field in obj._meta.fields:
        col = field.column
        if col in excluded or field.name in excluded:
            continue
        raw = getattr(obj, field.attname)
        out[to_camel(col)] = serialize_value(raw)
    return out


def extract_model_fields(model_cls: type[models.Model], payload: dict, exclude: set[str] | None = None) -> dict:
    """Map either camelCase or snake_case payload keys to valid Django model field/attnames."""
    excluded = exclude or set()
    col_to_att = {}
    for field in model_cls._meta.fields:
        col_to_att[field.column] = (field.attname, field)
        col_to_att[field.name] = (field.attname, field)

    cleaned: dict = {}
    for key, val in (payload or {}).items():
        snake = to_snake(key)
        target = col_to_att.get(key) or col_to_att.get(snake)
        if not target:
            continue
        attname, field = target
        if field.column in excluded or field.name in excluded:
            continue
        if val == "" and field.null and not isinstance(field, (models.TextField, models.CharField)):
            val = None
        cleaned[attname] = val
    return cleaned


def has_valid_service_secret(request) -> bool:
    secret = request.headers.get("X-Service-Secret", "")
    expected = getattr(settings, "JWT_SECRET", "") or ""
    return bool(secret and expected and hmac.compare_digest(secret, expected))


class HasServiceSecretOrRoles(BasePermission):
    """Allows trusted server-to-server calls (Next.js) or authenticated users with allowed roles."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view) -> bool:
        if has_valid_service_secret(request):
            return True
        user = getattr(request, "user", None)
        if not isinstance(user, AppUser) or user.status != UserStatus.ACTIVE:
            return False
        if not self.allowed_roles:
            return True
        return user.role in self.allowed_roles


def service_or_roles(*roles: str):
    class _Perm(HasServiceSecretOrRoles):
        allowed_roles = roles

    return _Perm
