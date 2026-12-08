import uuid
from django.db import models
from thecampuzvox.db_fields import TextArrayField


class CampusEvent(models.Model):
    """Maps to `public.events`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="events",
    )
    title = models.TextField()
    description = models.TextField(null=True, blank=True)
    type = models.TextField()
    event_date = models.DateTimeField()
    venue = models.TextField()
    is_inter_college = models.BooleanField(default=True)
    registration_limit = models.IntegerField(null=True, blank=True)
    registration_mode = models.TextField(default="internal")
    external_url = models.TextField(null=True, blank=True)
    youtube_live_id = models.TextField(null=True, blank=True)
    image = models.TextField(null=True, blank=True)
    created_by = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="created_by",
        related_name="created_events",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "events"
        ordering = ["event_date"]

    def __str__(self) -> str:
        return self.title


class Registration(models.Model):
    """Maps to `public.registrations` (event E-Pass RSVP)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(
        CampusEvent,
        on_delete=models.CASCADE,
        db_column="event_id",
        related_name="registrations",
    )
    student = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.CASCADE,
        db_column="student_id",
        related_name="event_registrations",
    )
    pass_code = models.TextField(unique=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "registrations"
        unique_together = [("event", "student")]

    def __str__(self) -> str:
        return self.pass_code


class Vacancy(models.Model):
    """Maps to `public.vacancies`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="vacancies",
    )
    title = models.TextField()
    organisation = models.TextField()
    sector = models.TextField()
    location = models.TextField()
    deadline = models.DateTimeField()
    description = models.TextField()
    apply_url = models.TextField(null=True, blank=True)
    streams = TextArrayField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "vacancies"
        ordering = ["deadline"]

    def __str__(self) -> str:
        return f"{self.title} — {self.organisation}"


class Application(models.Model):
    """Maps to `public.applications`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vacancy = models.ForeignKey(
        Vacancy,
        on_delete=models.CASCADE,
        db_column="vacancy_id",
        related_name="applications",
    )
    student = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.CASCADE,
        db_column="student_id",
        related_name="job_applications",
    )
    resume_path = models.TextField()
    status = models.TextField(default="Submitted")
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "applications"
        unique_together = [("vacancy", "student")]


class Scholarship(models.Model):
    """Maps to `public.scholarships`."""

    id = models.TextField(primary_key=True)
    name = models.TextField()
    provider = models.TextField()
    eligibility = models.TextField(null=True, blank=True)
    levels = TextArrayField()
    max_family_income = models.IntegerField(null=True, blank=True)
    amount = models.TextField(null=True, blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    url = models.TextField(null=True, blank=True)
    provenance = models.JSONField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "scholarships"

    def __str__(self) -> str:
        return self.name


class Exam(models.Model):
    """Maps to `public.exams`."""

    id = models.TextField(primary_key=True)
    name = models.TextField()
    track = models.TextField(null=True, blank=True)
    conducting_body = models.TextField(null=True, blank=True)
    exam_date = models.DateTimeField(null=True, blank=True)
    exam_date_label = models.TextField(null=True, blank=True)
    registration_deadline = models.DateTimeField(null=True, blank=True)
    registration_label = models.TextField(null=True, blank=True)
    url = models.TextField(null=True, blank=True)
    provenance = models.JSONField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "exams"

    def __str__(self) -> str:
        return self.name


class AdmissionAlert(models.Model):
    """Maps to `public.admission_alerts`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="admission_alerts",
    )
    course = models.TextField(null=True, blank=True)
    stream = models.TextField(null=True, blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    portal_url = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "admission_alerts"


class StudyHack(models.Model):
    """Maps to `public.study_hacks`."""

    id = models.TextField(primary_key=True)
    domain = models.TextField(null=True, blank=True)
    title = models.TextField(null=True, blank=True)
    roadmap = TextArrayField()
    market_trend = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "study_hacks"

    def __str__(self) -> str:
        return self.title or self.id
