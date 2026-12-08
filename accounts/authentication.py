import uuid
from rest_framework import authentication, exceptions
from .models import AppUser, UserStatus
from .tokens import ACCESS_COOKIE, decode_token


class CxvJWTAuthentication(authentication.BaseAuthentication):
    """Authenticates Bearer JWT or `cxv_at` cookie against `public.users`."""

    keyword = "Bearer"

    def authenticate(self, request):
        token = None
        auth_header = authentication.get_authorization_header(request).decode("utf-8")
        if auth_header.startswith(f"{self.keyword} "):
            token = auth_header[len(self.keyword) + 1 :].strip()
        elif ACCESS_COOKIE in request.COOKIES:
            token = request.COOKIES.get(ACCESS_COOKIE)

        if not token:
            return None

        payload = decode_token(token, "access")
        if not payload:
            raise exceptions.AuthenticationFailed("Invalid or expired access token.")

        try:
            user_id = uuid.UUID(str(payload["sub"]))
        except ValueError as exc:
            raise exceptions.AuthenticationFailed("Invalid token subject.") from exc

        user = AppUser.objects.select_related("institution").filter(id=user_id).first()
        if not user:
            raise exceptions.AuthenticationFailed("User account not found.")
        if user.status != UserStatus.ACTIVE:
            raise exceptions.AuthenticationFailed("Account is not active.")

        return (user, payload)

    def authenticate_header(self, request):
        return self.keyword
