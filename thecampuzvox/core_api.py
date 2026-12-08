from __future__ import annotations

from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import AppUser, RefreshToken, UserRole
from institutions.models import Institution
from newsroom.models import AdSlot, Alert, Epaper, Post
from opportunities.models import (
    AdmissionAlert,
    Application,
    CampusEvent,
    Exam,
    Registration,
    Scholarship,
    StudyHack,
    Vacancy,
)
from thecampuzvox.bridge import extract_model_fields, instance_to_camel, service_or_roles

CORE_TABLES = [
    ("institutions", Institution, "id"),
    ("users", AppUser, "id"),
    ("posts", Post, "id"),
    ("events", CampusEvent, "id"),
    ("registrations", Registration, "id"),
    ("epapers", Epaper, "id"),
    ("vacancies", Vacancy, "id"),
    ("applications", Application, "id"),
    ("scholarships", Scholarship, "id"),
    ("exams", Exam, "id"),
    ("admissionAlerts", AdmissionAlert, "id"),
    ("studyHacks", StudyHack, "id"),
    ("adSlots", AdSlot, "id"),
    ("alerts", Alert, "id"),
    ("refreshTokens", RefreshToken, "jti"),
]


class CoreDatabaseBridgeView(APIView):
    """
    GET / PUT /api/v1/core/db/
    Server-to-server bridge mirroring Next.js `Database` shape directly on PostgreSQL 16.
    Guarded by X-Service-Secret or Super Admin JWT.
    """

    permission_classes = [service_or_roles(UserRole.SUPER_ADMIN)]

    def get(self, _request):
        payload = {}
        for json_key, model_cls, _pk in CORE_TABLES:
            payload[json_key] = [instance_to_camel(obj) for obj in model_cls.objects.all()]
        return Response(payload, status=status.HTTP_200_OK)

    @transaction.atomic
    def put(self, request):
        data = request.data or {}
        for json_key, model_cls, pk_field in CORE_TABLES:
            rows = data.get(json_key)
            if not isinstance(rows, list):
                continue
            for row in rows:
                pk_val = row.get(pk_field)
                if not pk_val:
                    continue
                fields = extract_model_fields(model_cls, row, exclude={pk_field})
                # Preserve existing password_hash if omitted during non-password user updates
                if model_cls is AppUser and not fields.get("password_hash"):
                    existing = AppUser.objects.filter(id=pk_val).values("password_hash").first()
                    if existing:
                        fields["password_hash"] = existing["password_hash"]
                model_cls.objects.update_or_create(**{pk_field: pk_val}, defaults=fields)
        return Response({"success": True}, status=status.HTTP_200_OK)
