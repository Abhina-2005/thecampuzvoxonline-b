import uuid
from django.db import models


class UserRole(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    COLLEGE_ADMIN = "college_admin", "College Admin"
    REPORTER = "reporter", "Reporter"
    STUDENT = "student", "Student"
    INTERN = "intern", "Intern"
    PROOF_READER = "proof_reader", "Proof Reader"


class UserStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    REJECTED = "rejected", "Rejected"


class AppUser(models.Model):
    """Maps to the existing PostgreSQL `public.users` table."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    name = models.TextField()
    password_hash = models.TextField()
    role = models.TextField(choices=UserRole.choices, default=UserRole.STUDENT)
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="users",
    )
    preferences = models.JSONField(default=dict, blank=True)
    status = models.TextField(choices=UserStatus.choices, default=UserStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "users"
        ordering = ["-created_at"]

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    @property
    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE

    def __str__(self) -> str:
        return f"{self.email} ({self.role})"


class RefreshToken(models.Model):
    """Maps to `public.refresh_tokens` for JWT refresh-token rotation & revocation."""

    jti = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(
        AppUser,
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="refresh_tokens",
    )
    expires_at = models.DateTimeField()
    revoked = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = "refresh_tokens"

    def __str__(self) -> str:
        return f"{self.user_id} [{self.jti}]"
