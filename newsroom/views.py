from __future__ import annotations

from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import UserRole
from thecampuzvox.bridge import extract_model_fields, instance_to_camel, service_or_roles
from .models import AdSlot, Alert, Epaper, Post


class PostListCreateView(APIView):
    """GET / POST /api/v1/news/posts/"""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.REPORTER, UserRole.SUPER_ADMIN)()]

    def get(self, request):
        qs = Post.objects.all()
        req_status = request.query_params.get("status", "published")
        category = request.query_params.get("category")
        series = request.query_params.get("series")
        search = request.query_params.get("search")
        if req_status != "all":
            qs = qs.filter(status=req_status)
        if category:
            qs = qs.filter(category__iexact=category)
        if series:
            qs = qs.filter(series__iexact=series)
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(summary__icontains=search))
        return Response({"posts": [instance_to_camel(p) for p in qs]})

    def post(self, request):
        fields = extract_model_fields(Post, request.data or {}, exclude={"created_at"})
        post = Post.objects.create(**fields)
        return Response({"post": instance_to_camel(post)}, status=status.HTTP_201_CREATED)


class PostDetailView(APIView):
    """GET /api/v1/news/posts/<slug_or_id>/"""

    permission_classes = [AllowAny]

    def get(self, _request, slug_or_id: str):
        import uuid

        post = None
        try:
            parsed = uuid.UUID(slug_or_id)
            post = Post.objects.filter(id=parsed).first()
        except ValueError:
            pass
        if not post:
            post = Post.objects.filter(slug=slug_or_id).first()
        if not post:
            return Response({"error": "Post not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"post": instance_to_camel(post)})


class EpaperListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        qs = Epaper.objects.all()
        date_q = request.query_params.get("date")
        if date_q:
            qs = qs.filter(publish_date=date_q)
        return Response({"epapers": [instance_to_camel(e) for e in qs]})


class AdSlotListView(APIView):
    permission_classes = [AllowAny]

    def get(self, _request):
        qs = AdSlot.objects.filter(enabled=True)
        return Response({"adSlots": [instance_to_camel(a) for a in qs]})


class AlertListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [service_or_roles(UserRole.SUPER_ADMIN, UserRole.PROOF_READER, UserRole.REPORTER)()]

    def get(self, _request):
        qs = Alert.objects.all()[:50]
        return Response({"alerts": [instance_to_camel(a) for a in qs]})

    def post(self, request):
        fields = extract_model_fields(Alert, request.data or {}, exclude={"created_at"})
        alert = Alert.objects.create(**fields)
        return Response({"alert": instance_to_camel(alert)}, status=status.HTTP_201_CREATED)
