from rest_framework.permissions import BasePermission
from .models import AppUser, UserRole, UserStatus


class IsActiveAppUser(BasePermission):
    """Allows any authenticated, active Campuz Vox user."""

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        return isinstance(user, AppUser) and user.status == UserStatus.ACTIVE


def require_roles(*allowed_roles: str):
    """Build a DRF permission class enforcing specific Campuz Vox roles."""

    class RolePermission(BasePermission):
        def has_permission(self, request, view) -> bool:
            user = getattr(request, "user", None)
            return (
                isinstance(user, AppUser)
                and user.status == UserStatus.ACTIVE
                and user.role in allowed_roles
            )

    return RolePermission


IsSuperAdmin = require_roles(UserRole.SUPER_ADMIN)
IsProofReaderOrAdmin = require_roles(UserRole.PROOF_READER, UserRole.SUPER_ADMIN)
IsInternOrAdmin = require_roles(UserRole.INTERN, UserRole.SUPER_ADMIN)
IsReporterOrAdmin = require_roles(UserRole.REPORTER, UserRole.SUPER_ADMIN)
IsCollegeAdminOrAdmin = require_roles(UserRole.COLLEGE_ADMIN, UserRole.SUPER_ADMIN)
IsStudentOrAdmin = require_roles(UserRole.STUDENT, UserRole.SUPER_ADMIN)
