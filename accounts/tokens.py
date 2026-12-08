from __future__ import annotations

from datetime import datetime, timedelta, timezone
from importlib.util import find_spec
import uuid
from django.conf import settings
from .models import AppUser, RefreshToken

ACCESS_COOKIE = "cxv_at"
REFRESH_COOKIE = "cxv_rt"
ACCESS_TTL_SECONDS = 7 * 24 * 3600
REFRESH_TTL_SECONDS = 30 * 24 * 3600

ROLE_HOME = {
    "super_admin": "/admin",
    "college_admin": "/institution/dashboard",
    "reporter": "/reporter/dashboard",
    "student": "/student/dashboard",
    "intern": "/intern/dashboard",
    "proof_reader": "/proofreader/dashboard",
}


def _get_jwt():
    if not find_spec("jwt"):
        raise RuntimeError("PyJWT package is required for JWT token operations.")
    import jwt

    return jwt


def sign_access_token(user: AppUser) -> str:
    jwt = _get_jwt()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "name": user.name,
        "inst": str(user.institution_id) if user.institution_id else None,
        "typ": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=ACCESS_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def sign_refresh_token(user_id: uuid.UUID, jti: uuid.UUID) -> str:
    jwt = _get_jwt()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "jti": str(jti),
        "typ": "refresh",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=REFRESH_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def decode_token(token: str, expected_type: str) -> dict | None:
    if not token:
        return None
    jwt = _get_jwt()
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except Exception:
        return None
    if payload.get("typ") != expected_type or not payload.get("sub"):
        return None
    return payload


def issue_session_tokens(user: AppUser) -> tuple[str, str]:
    """Create a persistent RefreshToken record and return (access, refresh)."""
    now = datetime.now(timezone.utc)
    # Clean expired/revoked tokens opportunistically for this user
    RefreshToken.objects.filter(user=user, expires_at__lte=now).delete()

    jti = uuid.uuid4()
    RefreshToken.objects.create(
        jti=jti,
        user=user,
        expires_at=now + timedelta(seconds=REFRESH_TTL_SECONDS),
        revoked=False,
    )
    return sign_access_token(user), sign_refresh_token(user.id, jti)


def rotate_refresh_token(raw_refresh: str) -> tuple[AppUser, str, str] | None:
    """Rotate refresh token; revoke all sessions for the user on token reuse."""
    payload = decode_token(raw_refresh, "refresh")
    if not payload or not payload.get("jti"):
        return None

    try:
        jti = uuid.UUID(str(payload["jti"]))
        user_id = uuid.UUID(str(payload["sub"]))
    except ValueError:
        return None

    rec = RefreshToken.objects.select_related("user").filter(jti=jti).first()
    if rec:
        if rec.revoked:
            # Reuse of an already-revoked token signals potential theft: revoke all sessions
            RefreshToken.objects.filter(user_id=rec.user_id).update(revoked=True)
            return None
        if rec.expires_at <= datetime.now(timezone.utc):
            rec.revoked = True
            rec.save(update_fields=["revoked"])
            return None
        rec.revoked = True
        rec.save(update_fields=["revoked"])
        user = rec.user
    else:
        user = AppUser.objects.filter(id=user_id).first()

    if not user or not user.is_active:
        return None

    access, new_refresh = issue_session_tokens(user)
    return user, access, new_refresh


def revoke_refresh_token(raw_refresh: str) -> None:
    payload = decode_token(raw_refresh, "refresh")
    if not payload or not payload.get("jti"):
        return
    try:
        jti = uuid.UUID(str(payload["jti"]))
    except ValueError:
        return
    RefreshToken.objects.filter(jti=jti).update(revoked=True)
