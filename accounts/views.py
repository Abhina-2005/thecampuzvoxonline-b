from __future__ import annotations

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AppUser, UserRole, UserStatus
from .password import hash_password, verify_password
from .permissions import IsActiveAppUser, IsSuperAdmin
from .serializers import (
    AdminUserUpdateSerializer,
    AppUserPublicSerializer,
    LoginSerializer,
    MeUpdateSerializer,
    RegisterSerializer,
)
from .tokens import (
    ACCESS_COOKIE,
    ACCESS_TTL_SECONDS,
    REFRESH_COOKIE,
    REFRESH_TTL_SECONDS,
    ROLE_HOME,
    issue_session_tokens,
    revoke_refresh_token,
    rotate_refresh_token,
)

PUBLIC_SIGNUP_ROLES = {
    UserRole.STUDENT,
    UserRole.INTERN,
    UserRole.REPORTER,
    UserRole.COLLEGE_ADMIN,
}


def _set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    secure = not settings.DEBUG
    response.set_cookie(
        ACCESS_COOKIE,
        access,
        max_age=ACCESS_TTL_SECONDS,
        httponly=True,
        samesite="Lax",
        secure=secure,
        path="/",
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh,
        max_age=REFRESH_TTL_SECONDS,
        httponly=True,
        samesite="Lax",
        secure=secure,
        path="/",
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE, path="/")
    response.delete_cookie(REFRESH_COOKIE, path="/")


def _resolve_user(identifier: str) -> AppUser | None:
    clean = identifier.strip().lower()
    if not clean:
        return None
    if "@" in clean:
        return AppUser.objects.select_related("institution").filter(email__iexact=clean).first()

    # Match short username before '@' or normalized full name (mirrors Next.js resolveUserIdentifier)
    user = AppUser.objects.select_related("institution").filter(email__istartswith=f"{clean}@").first()
    if user:
        return user
    for candidate in AppUser.objects.select_related("institution").all():
        if candidate.name.strip().lower().replace(" ", "") == clean.replace(" ", ""):
            return candidate
    return None


class LoginView(APIView):
    """POST /api/v1/auth/login/ — Authenticate against `public.users` bcrypt hashes."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        identifier = serializer.validated_data["resolved_identifier"]
        password = serializer.validated_data["password"]

        user = _resolve_user(identifier)
        if not user or not verify_password(password, user.password_hash):
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if user.status == UserStatus.PENDING_APPROVAL:
            return Response(
                {"error": "Your account is awaiting admin approval."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if user.status == UserStatus.REJECTED:
            return Response(
                {"error": "This account has been rejected or disabled."},
                status=status.HTTP_403_FORBIDDEN,
            )

        access, refresh = issue_session_tokens(user)
        user_data = AppUserPublicSerializer(user).data
        res = Response(
            {
                "user": user_data,
                "access": access,
                "refresh": refresh,
                "home": ROLE_HOME.get(user.role, "/mainpage"),
            },
            status=status.HTTP_200_OK,
        )
        _set_auth_cookies(res, access, refresh)
        return res


def _register_user(request) -> Response:
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    is_admin_caller = (
        isinstance(request.user, AppUser)
        and request.user.is_active
        and request.user.role == UserRole.SUPER_ADMIN
    )
    role = data["role"]
    if not is_admin_caller and role not in PUBLIC_SIGNUP_ROLES:
        return Response(
            {"error": f"Self-registration is not allowed for role '{role}'."},
            status=status.HTTP_403_FORBIDDEN,
        )

    initial_status = (
        UserStatus.ACTIVE
        if (is_admin_caller or role == UserRole.STUDENT)
        else UserStatus.PENDING_APPROVAL
    )

    user = AppUser.objects.create(
        email=data["email"],
        name=data["name"].strip(),
        password_hash=hash_password(data["password"]),
        role=role,
        institution_id=data.get("institution_id"),
        preferences=data.get("preferences") or {"streams": [], "exams": []},
        status=initial_status,
    )

    payload = {"user": AppUserPublicSerializer(user).data}
    if user.status == UserStatus.ACTIVE and not is_admin_caller:
        access, refresh = issue_session_tokens(user)
        payload["access"] = access
        payload["refresh"] = refresh
        payload["home"] = ROLE_HOME.get(user.role, "/mainpage")
        res = Response(payload, status=status.HTTP_201_CREATED)
        _set_auth_cookies(res, access, refresh)
        return res

    return Response(payload, status=status.HTTP_201_CREATED)


class RegisterView(APIView):
    """POST /api/v1/auth/register/ — Register new account (students active immediately; staff pending)."""

    permission_classes = [AllowAny]

    def post(self, request):
        return _register_user(request)


class RefreshView(APIView):
    """POST /api/v1/auth/refresh/ — Rotate refresh token and issue fresh access/refresh pair."""

    permission_classes = [AllowAny]

    def post(self, request):
        raw_refresh = request.data.get("refresh") or request.COOKIES.get(REFRESH_COOKIE)
        if not raw_refresh:
            return Response({"error": "Refresh token is required."}, status=status.HTTP_401_UNAUTHORIZED)

        rotated = rotate_refresh_token(raw_refresh)
        if not rotated:
            res = Response({"error": "Invalid or expired refresh token."}, status=status.HTTP_401_UNAUTHORIZED)
            _clear_auth_cookies(res)
            return res

        user, access, new_refresh = rotated
        res = Response(
            {
                "user": AppUserPublicSerializer(user).data,
                "access": access,
                "refresh": new_refresh,
            },
            status=status.HTTP_200_OK,
        )
        _set_auth_cookies(res, access, new_refresh)
        return res


class LogoutView(APIView):
    """POST /api/v1/auth/logout/ — Revoke refresh token and clear session cookies."""

    permission_classes = [AllowAny]

    def post(self, request):
        raw_refresh = request.data.get("refresh") or request.COOKIES.get(REFRESH_COOKIE)
        if raw_refresh:
            revoke_refresh_token(raw_refresh)
        res = Response({"ok": True}, status=status.HTTP_200_OK)
        _clear_auth_cookies(res)
        return res


class MeView(APIView):
    """GET/PATCH /api/v1/auth/me/ — Current user profile and preferences."""

    permission_classes = [IsActiveAppUser]

    def get(self, request):
        return Response({"user": AppUserPublicSerializer(request.user).data})

    def patch(self, request):
        serializer = MeUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user: AppUser = request.user
        update_fields = []

        if "name" in serializer.validated_data:
            user.name = serializer.validated_data["name"].strip()
            update_fields.append("name")
        if "preferences" in serializer.validated_data:
            merged = dict(user.preferences or {})
            merged.update(serializer.validated_data["preferences"])
            user.preferences = merged
            update_fields.append("preferences")

        if update_fields:
            user.save(update_fields=update_fields)
        return Response({"user": AppUserPublicSerializer(user).data})


class AdminUserListView(APIView):
    """GET/POST /api/v1/auth/users/ — Super Admin user management."""

    permission_classes = [IsSuperAdmin]

    def get(self, request):
        qs = AppUser.objects.select_related("institution").all()
        role = request.query_params.get("role")
        user_status = request.query_params.get("status")
        if role:
            qs = qs.filter(role=role)
        if user_status:
            qs = qs.filter(status=user_status)
        return Response({"users": AppUserPublicSerializer(qs, many=True).data})

    def post(self, request):
        return _register_user(request)


class AdminUserDetailView(APIView):
    """GET/PATCH /api/v1/auth/users/<id>/ — Super Admin approve/reject/assign role."""

    permission_classes = [IsSuperAdmin]

    def get(self, request, user_id):
        user = get_object_or_404(AppUser, id=user_id)
        return Response({"user": AppUserPublicSerializer(user).data})

    def patch(self, request, user_id):
        user = get_object_or_404(AppUser, id=user_id)
        serializer = AdminUserUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        update_fields = []
        if "name" in data:
            user.name = data["name"].strip()
            update_fields.append("name")
        if "role" in data:
            user.role = data["role"]
            update_fields.append("role")
        if "status" in data:
            user.status = data["status"]
            update_fields.append("status")
        if "institution_id" in data:
            user.institution_id = data["institution_id"]
            update_fields.append("institution_id")

        if update_fields:
            user.save(update_fields=update_fields)
        return Response({"user": AppUserPublicSerializer(user).data})
