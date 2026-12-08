from __future__ import annotations

from datetime import datetime, timezone
import uuid
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import AppUser, UserRole
from thecampuzvox.bridge import (
    extract_model_fields,
    has_valid_service_secret,
    instance_to_camel,
    service_or_roles,
)
from .models import (
    ClubActivity,
    EventReport,
    ExamNotification,
    JobVacancy,
    NssActivity,
    ReportReviewHistory,
    ScholarshipFellowship,
    SportsAchievement,
)

MODULE_MODEL_MAP = {
    "job_vacancy": JobVacancy,
    "exam_notification": ExamNotification,
    "scholarship_fellowship": ScholarshipFellowship,
    "event_report": EventReport,
    "sports_achievement": SportsAchievement,
    "nss_activity": NssActivity,
    "club_activity": ClubActivity,
}


def _unified_summary(module_type: str, obj) -> dict:
    data = instance_to_camel(obj)
    if module_type == "job_vacancy":
        title = data.get("jobTitle") or "Untitled Job Opening"
        subtitle = f"{data.get('workType') or 'Full-Time'} • {data.get('jobLocation') or 'Kerala'}"
        org = data.get("organizationName") or "Unknown Org"
        cat = data.get("employmentSector") or "General"
        closing = data.get("applicationClosingDate") or "—"
        poster = data.get("jobPosterUrl")
        logo = data.get("companyLogoUrl")
    elif module_type == "exam_notification":
        title = data.get("examName") or "Untitled Exam"
        subtitle = f"{data.get('targetCandidateLevel') or 'General'} • {data.get('examMode') or 'CBT'}"
        org = data.get("conductingAuthority") or "Unknown Authority"
        cat = data.get("examCategory") or "General"
        closing = data.get("applicationClosingDate") or "—"
        poster = data.get("notificationPosterUrl")
        logo = None
    elif module_type == "scholarship_fellowship":
        title = data.get("schemeName") or "Untitled Scholarship"
        subtitle = f"{data.get('programType') or 'Scholarship'} • {data.get('amountFinancialBenefit') or 'Financial Aid'}"
        org = data.get("fundingAgency") or "Funding Agency"
        cat = data.get("categoryFocus") or "General"
        closing = data.get("applicationClosingDate") or "—"
        poster = data.get("bannerImageUrl")
        logo = None
    elif module_type == "event_report":
        title = data.get("eventTitle") or "Untitled Event Report"
        subtitle = f"{data.get('eventCategory') or 'Activity'} • {data.get('organizingDepartment') or 'Department'}"
        org = data.get("collegeName") or "College"
        cat = data.get("eventCategory") or "Event"
        closing = data.get("eventStartDate") or "—"
        poster = data.get("coverPhotoUrl") or data.get("brochurePosterUrl")
        logo = None
    elif module_type == "sports_achievement":
        title = f"{data.get('positionMedalWon') or 'Achievement'}: {data.get('studentNames') or 'Sports Winner'}"
        subtitle = f"{data.get('sportsDiscipline') or 'Sports'} • {data.get('tournamentName') or 'Championship'}"
        org = data.get("collegeName") or "College"
        cat = data.get("competitionLevel") or "Sports"
        closing = data.get("eventStartDate") or "—"
        poster = data.get("podiumPhotoUrl") or data.get("actionPhotoUrl") or data.get("studentProfilePhotoUrl")
        logo = None
    elif module_type == "nss_activity":
        title = data.get("activityTitle") or "Untitled NSS Activity"
        subtitle = f"{data.get('nssUnitNumber') or 'NSS Unit'} • {data.get('activityCategory') or 'Community'}"
        org = data.get("collegeName") or "College"
        cat = data.get("activityCategory") or "NSS Outreach"
        closing = data.get("activityStartDate") or "—"
        gallery = data.get("actionPhotoUrls") or []
        poster = data.get("bannerPosterUrl") or (gallery[0] if gallery else None)
        logo = None
    else:  # club_activity
        title = data.get("activityTitle") or "Untitled Club Activity"
        subtitle = f"{data.get('clubName') or 'Student Club'} • {data.get('activityScale') or 'College Level'}"
        org = data.get("collegeName") or "College"
        cat = data.get("clubName") or "Club Activity"
        closing = data.get("activityStartDate") or "—"
        gallery = data.get("actionPhotoUrls") or []
        poster = data.get("bannerPosterUrl") or (gallery[0] if gallery else None)
        logo = None

    return {
        "id": data["id"],
        "moduleType": module_type,
        "title": title,
        "subtitle": subtitle,
        "organization": org,
        "category": cat,
        "applicationClosingDate": closing,
        "status": data["status"],
        "createdAt": data.get("createdAt"),
        "submittedAt": data.get("submittedAt"),
        "updatedAt": data.get("updatedAt"),
        "createdBy": data.get("createdBy"),
        "createdByName": data.get("createdByName"),
        "createdByEmail": data.get("createdByEmail"),
        "adminReviewNotes": data.get("adminReviewNotes"),
        "rejectionReason": data.get("rejectionReason"),
        "logoUrl": logo,
        "posterUrl": poster,
        "data": data,
    }


def _can_read_unpublished(request) -> bool:
    if has_valid_service_secret(request):
        return True
    user = getattr(request, "user", None)
    return isinstance(user, AppUser) and user.is_active


def _filter_queryset(qs, request):
    req_status = request.query_params.get("status")
    created_by = request.query_params.get("created_by")
    if not _can_read_unpublished(request):
        qs = qs.filter(status__in=["approved", "published"])
    elif req_status:
        qs = qs.filter(status=req_status)
    if created_by:
        try:
            qs = qs.filter(created_by=uuid.UUID(created_by))
        except ValueError:
            qs = qs.none()
    return qs


class UnifiedSubmissionsView(APIView):
    """GET /api/v1/submissions/unified/ — Aggregated submissions and counts across all 7 modules."""

    permission_classes = [AllowAny]

    def get(self, request):
        mod_filter = request.query_params.get("module_type")
        if mod_filter and mod_filter not in MODULE_MODEL_MAP:
            return Response({"error": f"Invalid module_type '{mod_filter}'."}, status=status.HTTP_400_BAD_REQUEST)

        targets = {mod_filter: MODULE_MODEL_MAP[mod_filter]} if mod_filter else MODULE_MODEL_MAP
        items = []
        for m_type, model_cls in targets.items():
            qs = _filter_queryset(model_cls.objects.all(), request)
            for obj in qs:
                items.append(_unified_summary(m_type, obj))

        items.sort(key=lambda x: x.get("updatedAt") or "", reverse=True)
        counts = {
            "total": len(items),
            "draft": sum(1 for x in items if x["status"] == "draft"),
            "pendingReview": sum(1 for x in items if x["status"] in {"pending_review", "pending_proofreading"}),
            "pendingProofreading": sum(1 for x in items if x["status"] in {"pending_proofreading", "pending_review"}),
            "underReview": sum(1 for x in items if x["status"] == "under_review"),
            "correctionsRequired": sum(1 for x in items if x["status"] in {"corrections_required", "changes_requested"}),
            "pendingAdminApproval": sum(1 for x in items if x["status"] == "pending_admin_approval"),
            "approved": sum(1 for x in items if x["status"] in {"approved", "published"}),
            "changesRequested": sum(1 for x in items if x["status"] in {"changes_requested", "corrections_required"}),
            "rejected": sum(1 for x in items if x["status"] == "rejected"),
            "expired": sum(1 for x in items if x["status"] == "expired"),
            "archived": sum(1 for x in items if x["status"] == "archived"),
        }
        return Response({"items": items, "counts": counts})


class ModuleSubmissionListCreateView(APIView):
    """GET / POST /api/v1/submissions/<module_type>/"""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.INTERN, UserRole.PROOF_READER, UserRole.SUPER_ADMIN)()]

    def get(self, request, module_type: str):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)
        qs = _filter_queryset(model_cls.objects.all(), request)
        return Response({"items": [instance_to_camel(obj) for obj in qs]})

    def post(self, request, module_type: str):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)

        payload = dict(request.data or {})
        raw_id = payload.get("id")
        try:
            item_id = uuid.UUID(str(raw_id)) if raw_id else uuid.uuid4()
        except ValueError:
            item_id = uuid.uuid4()

        fields = extract_model_fields(model_cls, payload, exclude={"id", "created_at", "updated_at"})
        user = getattr(request, "user", None)
        if isinstance(user, AppUser) and not fields.get("created_by"):
            fields["created_by"] = user.id
            fields.setdefault("created_by_name", user.name)
            fields.setdefault("created_by_email", user.email)

        obj, _ = model_cls.objects.update_or_create(id=item_id, defaults=fields)
        return Response({"item": instance_to_camel(obj)}, status=status.HTTP_200_OK)


class ModuleSubmissionDetailView(APIView):
    """GET / PUT / DELETE /api/v1/submissions/<module_type>/<uuid:item_id>/"""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.INTERN, UserRole.PROOF_READER, UserRole.SUPER_ADMIN)()]

    def get(self, request, module_type: str, item_id):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)
        obj = model_cls.objects.filter(id=item_id).first()
        if not obj:
            return Response({"error": "Record not found."}, status=status.HTTP_404_NOT_FOUND)
        if not _can_read_unpublished(request) and obj.status not in {"approved", "published"}:
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        return Response({"item": instance_to_camel(obj)})

    def put(self, request, module_type: str, item_id):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)
        fields = extract_model_fields(model_cls, request.data or {}, exclude={"id", "created_at", "updated_at"})
        obj, _ = model_cls.objects.update_or_create(id=item_id, defaults=fields)
        return Response({"item": instance_to_camel(obj)})

    def delete(self, _request, module_type: str, item_id):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)
        deleted, _ = model_cls.objects.filter(id=item_id).delete()
        if not deleted:
            return Response({"error": "Record not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"success": True})


class ModuleSubmissionTransitionView(APIView):
    """POST /api/v1/submissions/<module_type>/<uuid:item_id>/transition/ — Proofreader & workflow actions."""

    permission_classes = [service_or_roles(UserRole.INTERN, UserRole.PROOF_READER, UserRole.SUPER_ADMIN)]

    @transaction.atomic
    def post(self, request, module_type: str, item_id):
        model_cls = MODULE_MODEL_MAP.get(module_type)
        if not model_cls:
            return Response({"error": "Unknown submission module."}, status=status.HTTP_404_NOT_FOUND)

        obj = model_cls.objects.filter(id=item_id).first()
        if not obj:
            return Response({"error": "Record not found."}, status=status.HTTP_404_NOT_FOUND)

        body = request.data or {}
        new_status = body.get("status")
        if not new_status:
            return Response({"error": "Target status is required."}, status=status.HTTP_400_BAD_REQUEST)

        now = datetime.now(timezone.utc)
        prev_status = obj.status
        obj.status = new_status

        if new_status in {"pending_proofreading", "pending_review"} and not obj.submitted_at:
            obj.submitted_at = now

        actor = request.user if isinstance(request.user, AppUser) else None
        actor_id = body.get("actorId") or (str(actor.id) if actor else None)
        actor_name = body.get("actorName") or (actor.name if actor else "System")
        actor_email = body.get("actorEmail") or (actor.email if actor else None)
        actor_role = body.get("actorRole") or (actor.role if actor else "super_admin")

        if new_status in {"approved", "published"}:
            if actor_id:
                try:
                    obj.approved_by = uuid.UUID(str(actor_id))
                except ValueError:
                    pass
            obj.approved_at = now

        if actor_role in {"proof_reader", "super_admin"} and new_status in {
            "under_review",
            "corrections_required",
            "pending_admin_approval",
            "approved",
            "published",
        }:
            if actor_id:
                try:
                    uid = uuid.UUID(str(actor_id))
                    obj.proof_reader_id = uid
                    obj.current_reviewer_id = uid
                except ValueError:
                    pass
            obj.proof_reader_name = actor_name
            obj.proof_reader_email = actor_email
            obj.current_reviewer_name = actor_name
            if new_status in {"corrections_required", "pending_admin_approval", "approved", "published"}:
                obj.proofread_at = now

        if "adminReviewNotes" in body or "admin_review_notes" in body:
            obj.admin_review_notes = body.get("adminReviewNotes") or body.get("admin_review_notes")
        if "proofReaderNotes" in body or "proof_reader_notes" in body:
            obj.proof_reader_notes = body.get("proofReaderNotes") or body.get("proof_reader_notes")
        if "rejectionReason" in body or "rejection_reason" in body:
            obj.rejection_reason = body.get("rejectionReason") or body.get("rejection_reason")
        if "reviewChecklist" in body and isinstance(body["reviewChecklist"], dict):
            obj.review_checklist = body["reviewChecklist"]
        if "sectionCorrections" in body and isinstance(body["sectionCorrections"], dict):
            obj.section_corrections = body["sectionCorrections"]

        action = body.get("action") or "saved_review"
        notes = body.get("notes") or body.get("proofReaderNotes") or body.get("adminReviewNotes") or ""

        history_entry = {
            "id": str(uuid.uuid4()),
            "reportId": str(obj.id),
            "moduleType": module_type,
            "actorId": str(actor_id or ""),
            "actorName": actor_name,
            "actorEmail": actor_email,
            "actorRole": actor_role,
            "action": action,
            "fromStatus": prev_status,
            "toStatus": new_status,
            "notes": notes,
            "sectionCorrections": obj.section_corrections or {},
            "checklist": obj.review_checklist or {},
            "timestamp": now.isoformat(),
        }
        existing_hist = list(obj.review_history or [])
        existing_hist.append(history_entry)
        obj.review_history = existing_hist
        obj.save()

        actor_uuid = None
        if actor_id:
            try:
                actor_uuid = uuid.UUID(str(actor_id))
                if not AppUser.objects.filter(id=actor_uuid).exists():
                    actor_uuid = None
            except ValueError:
                actor_uuid = None

        ReportReviewHistory.objects.create(
            report_id=obj.id,
            module_type=module_type,
            actor_id=actor_uuid,
            actor_name=actor_name,
            actor_email=actor_email,
            actor_role=actor_role,
            action=action,
            from_status=prev_status,
            to_status=new_status,
            notes=notes,
            section_corrections=obj.section_corrections or {},
            checklist=obj.review_checklist or {},
        )

        return Response({"success": True, "item": instance_to_camel(obj)})
