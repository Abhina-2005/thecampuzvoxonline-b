from __future__ import annotations

import uuid
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import UserRole
from thecampuzvox.bridge import extract_model_fields, instance_to_camel, service_or_roles
from .models import (
    CollegeCampusLife,
    CollegeCourse,
    CollegeFacility,
    CollegeMediaAsset,
    CollegePlacementDetail,
    CollegeProfile,
    CollegeScholarship,
    Institution,
)

DEFAULT_COVER = "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=1600&q=80"


def _serialize_college_full(profile: CollegeProfile) -> dict:
    courses = CollegeCourse.objects.filter(college=profile)
    placement = CollegePlacementDetail.objects.filter(college=profile).first()
    facilities = CollegeFacility.objects.filter(college=profile).first()
    campus_life = CollegeCampusLife.objects.filter(college=profile).first()
    scholarships = CollegeScholarship.objects.filter(college=profile).first()
    media = CollegeMediaAsset.objects.filter(college=profile).order_by("display_order", "created_at")

    return {
        "profile": instance_to_camel(profile),
        "courses": [instance_to_camel(c) for c in courses],
        "placement": instance_to_camel(placement) if placement else {"collegeId": str(profile.id)},
        "facilities": instance_to_camel(facilities) if facilities else {"collegeId": str(profile.id)},
        "campusLife": instance_to_camel(campus_life) if campus_life else {"collegeId": str(profile.id)},
        "scholarships": instance_to_camel(scholarships) if scholarships else {"collegeId": str(profile.id)},
        "mediaAssets": [instance_to_camel(m) for m in media],
    }


def _sync_institution_bridge(profile: CollegeProfile) -> None:
    """Mirror submitted/approved college profiles into public `institutions` table."""
    if profile.status not in {"submitted", "approved", "pending_admin_approval"} or not profile.college_name:
        return
    slug = slugify(profile.college_name) or str(profile.id)[:8]
    courses = list(CollegeCourse.objects.filter(college=profile))
    placement = CollegePlacementDetail.objects.filter(college=profile).first()
    facilities = CollegeFacility.objects.filter(college=profile).first()
    campus_life = CollegeCampusLife.objects.filter(college=profile).first()
    media = list(CollegeMediaAsset.objects.filter(college=profile).order_by("display_order"))

    cover = next((m.external_url or m.storage_path for m in media if m.asset_type == "campus_photo" and (m.external_url or m.storage_path)), None) or DEFAULT_COVER
    logo = next((m.external_url or m.storage_path for m in media if m.asset_type == "logo" and (m.external_url or m.storage_path)), None) or profile.official_college_code or profile.college_name[:3].upper()

    courses_json = [
        {
            "name": c.course_name_specialization or "Course",
            "level": c.course_level if c.course_level in {"UG", "PG", "Diploma"} else "UG",
            "stream": c.department_name or "General",
            "seats": c.total_intake or 60,
            "annualFee": float(c.merit_tuition_fee) if c.merit_tuition_fee is not None else 35000,
            "facultyRatio": "1:15",
            "placementRate": float(placement.placement_percentage) if placement and placement.placement_percentage is not None else 85,
            "labs": [],
            "whyChoose": c.eligibility_criteria or "",
        }
        for c in courses
    ]

    hostel_avail = bool(campus_life and (campus_life.boys_hostel_available or campus_life.girls_hostel_available))
    safety_measures = (campus_life.campus_safety_measures or []) if campus_life else []
    total_fac = facilities.total_faculty_members if facilities and facilities.total_faculty_members else 0

    Institution.objects.update_or_create(
        id=profile.id,
        defaults={
            "name": profile.college_name,
            "slug": slug,
            "district": profile.district or "Kerala",
            "autonomous": profile.institution_category == "Autonomous",
            "naac_grade": profile.naac_grade or "Not Accredited",
            "cover_image": cover,
            "logo_text": logo,
            "tagline": f"Code: {profile.official_college_code} · Affiliated to {profile.affiliating_university or 'Kerala'}" if profile.official_college_code else (profile.affiliating_university or ""),
            "about": (facilities.labs_research_centers if facilities and facilities.labs_research_centers else profile.street_address) or "",
            "courses": courses_json,
            "hostel": hostel_avail,
            "hostel_safety": {"cctv": "24/7 CCTV Surveillance" in safety_measures, "wardens": 2, "rating": 4.5},
            "placement_rate": placement.placement_percentage if placement and placement.placement_percentage is not None else 85,
            "faculty_ratio": f"1:{max(10, round(total_fac / 8))}" if total_fac else "1:15",
            "apply_url": profile.official_website or "",
        },
    )


class InstitutionListView(APIView):
    """GET /api/v1/institutions/ — Public directory of institutions."""

    permission_classes = [AllowAny]

    def get(self, request):
        qs = Institution.objects.all()
        district = request.query_params.get("district")
        naac = request.query_params.get("naac_grade")
        search = request.query_params.get("search")
        if district:
            qs = qs.filter(district__iexact=district)
        if naac:
            qs = qs.filter(naac_grade__iexact=naac)
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(district__icontains=search) | Q(tagline__icontains=search))
        return Response({"institutions": [instance_to_camel(i) for i in qs]})


class InstitutionDetailView(APIView):
    """GET /api/v1/institutions/<slug_or_id>/ — Public institution details."""

    permission_classes = [AllowAny]

    def get(self, _request, slug_or_id: str):
        inst = None
        try:
            parsed = uuid.UUID(slug_or_id)
            inst = Institution.objects.filter(id=parsed).first()
        except ValueError:
            pass
        if not inst:
            inst = Institution.objects.filter(slug=slug_or_id).first()
        if not inst:
            return Response({"error": "Institution not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"institution": instance_to_camel(inst)})


class CollegeOnboardingListCreateView(APIView):
    """GET / POST /api/v1/colleges/ — List onboarding profiles or save full 7-table college profile."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.INTERN, UserRole.PROOF_READER, UserRole.COLLEGE_ADMIN, UserRole.SUPER_ADMIN)()]

    def get(self, request):
        qs = CollegeProfile.objects.all().order_by("-created_at")
        created_by = request.query_params.get("created_by")
        req_status = request.query_params.get("status")
        if created_by:
            qs = qs.filter(created_by__iexact=created_by)
        if req_status:
            qs = qs.filter(status=req_status)
        return Response({"colleges": [instance_to_camel(p) for p in qs]})

    @transaction.atomic
    def post(self, request):
        data = request.data or {}
        profile_in = data.get("profile") or {}
        college_id = profile_in.get("id")
        try:
            cid = uuid.UUID(str(college_id)) if college_id else uuid.uuid4()
        except ValueError:
            cid = uuid.uuid4()

        profile_fields = extract_model_fields(CollegeProfile, profile_in, exclude={"id", "created_at", "updated_at"})
        if not profile_fields.get("official_college_code"):
            profile_fields["official_college_code"] = None

        profile, _ = CollegeProfile.objects.update_or_create(id=cid, defaults=profile_fields)

        if "courses" in data and isinstance(data["courses"], list):
            CollegeCourse.objects.filter(college=profile).delete()
            for row in data["courses"]:
                c_fields = extract_model_fields(CollegeCourse, row, exclude={"id", "college_id", "created_at", "updated_at"})
                c_id = row.get("id")
                try:
                    c_uuid = uuid.UUID(str(c_id)) if c_id else uuid.uuid4()
                except ValueError:
                    c_uuid = uuid.uuid4()
                CollegeCourse.objects.create(id=c_uuid, college=profile, **c_fields)

        one_to_one_map = [
            ("placement", CollegePlacementDetail),
            ("facilities", CollegeFacility),
            ("campusLife", CollegeCampusLife),
            ("scholarships", CollegeScholarship),
        ]
        for key, model_cls in one_to_one_map:
            if key in data and isinstance(data[key], dict):
                fields = extract_model_fields(model_cls, data[key], exclude={"id", "college_id", "created_at", "updated_at"})
                model_cls.objects.update_or_create(college=profile, defaults=fields)

        if "mediaAssets" in data and isinstance(data["mediaAssets"], list):
            CollegeMediaAsset.objects.filter(college=profile).delete()
            for idx, row in enumerate(data["mediaAssets"]):
                m_fields = extract_model_fields(CollegeMediaAsset, row, exclude={"id", "college_id", "created_at", "updated_at"})
                m_fields.setdefault("display_order", idx)
                m_fields.setdefault("asset_type", "campus_photo")
                m_id = row.get("id")
                try:
                    m_uuid = uuid.UUID(str(m_id)) if m_id else uuid.uuid4()
                except ValueError:
                    m_uuid = uuid.uuid4()
                CollegeMediaAsset.objects.create(id=m_uuid, college=profile, **m_fields)

        _sync_institution_bridge(profile)
        return Response(_serialize_college_full(profile), status=status.HTTP_200_OK)


class CollegeOnboardingDetailView(APIView):
    """GET / DELETE /api/v1/colleges/<id_or_slug>/ — Retrieve full 7-table college profile or delete."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.INTERN, UserRole.PROOF_READER, UserRole.SUPER_ADMIN)()]

    def _find_profile(self, id_or_slug: str) -> CollegeProfile | None:
        try:
            parsed = uuid.UUID(id_or_slug)
            found = CollegeProfile.objects.filter(id=parsed).first()
            if found:
                return found
        except ValueError:
            pass
        inst = Institution.objects.filter(slug=id_or_slug).first()
        if inst:
            found = CollegeProfile.objects.filter(id=inst.id).first()
            if found:
                return found
        for p in CollegeProfile.objects.all():
            c_slug = slugify(p.college_name or "") or str(p.id)[:8]
            if c_slug == id_or_slug:
                return p
        return None

    def get(self, _request, id_or_slug: str):
        profile = self._find_profile(id_or_slug)
        if not profile:
            return Response({"error": "College profile not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_college_full(profile))

    @transaction.atomic
    def delete(self, _request, id_or_slug: str):
        profile = self._find_profile(id_or_slug)
        if not profile:
            return Response({"error": "College profile not found."}, status=status.HTTP_404_NOT_FOUND)
        cid = profile.id
        profile.delete()
        Institution.objects.filter(id=cid).delete()
        return Response({"success": True})


class ApprovedCollegesView(APIView):
    """GET /api/v1/colleges/approved/ — Merged list of approved onboarding profiles & institutions."""

    permission_classes = [AllowAny]

    def get(self, _request):
        options = []
        seen = set()
        for p in CollegeProfile.objects.filter(status__in=["submitted", "approved", "pending_admin_approval"]).order_by("-created_at"):
            name = (p.college_name or "").strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            options.append({"id": str(p.id), "name": name, "district": p.district or "Kerala"})
        for inst in Institution.objects.all():
            name = (inst.name or "").strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            options.append({"id": str(inst.id), "name": name, "district": inst.district or "Kerala"})
        options.sort(key=lambda x: x["name"])
        return Response({"colleges": options})
