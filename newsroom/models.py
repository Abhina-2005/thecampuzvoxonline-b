import uuid
from django.db import models
from thecampuzvox.db_fields import TextArrayField


class Post(models.Model):
    """Maps to `public.posts` (newsroom articles, series, video broadcasts)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="posts",
    )
    author = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="author_id",
        related_name="posts",
    )
    title = models.TextField()
    slug = models.TextField(unique=True)
    summary = models.TextField(null=True, blank=True)
    content = models.TextField()
    category = models.TextField()
    series = models.TextField(null=True, blank=True)
    youtube_video_id = models.TextField(null=True, blank=True)
    is_live_stream = models.BooleanField(default=False)
    images = models.JSONField(default=list, blank=True)
    attachment = models.TextField(null=True, blank=True)
    tags = TextArrayField()
    is_epaper_eligible = models.BooleanField(default=True)
    status = models.TextField(default="draft")
    views = models.IntegerField(default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "posts"
        ordering = ["-published_at", "-created_at"]

    def __str__(self) -> str:
        return self.title


class Epaper(models.Model):
    """Maps to `public.epapers` (daily statewide or campus chronicle editions)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    publish_date = models.DateField()
    institution = models.ForeignKey(
        "institutions.Institution",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_column="institution_id",
        related_name="epapers",
    )
    post_ids = models.JSONField(default=list, blank=True)
    pdf_path = models.TextField(null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="generated_by",
        related_name="generated_epapers",
    )

    class Meta:
        managed = False
        db_table = "epapers"
        ordering = ["-publish_date"]

    def __str__(self) -> str:
        return f"Epaper {self.publish_date}"


class AdSlot(models.Model):
    """Maps to `public.ad_slots`."""

    id = models.TextField(primary_key=True)
    label = models.TextField(null=True, blank=True)
    enabled = models.BooleanField(default=True)
    headline = models.TextField(null=True, blank=True)
    body = models.TextField(null=True, blank=True)
    link = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "ad_slots"

    def __str__(self) -> str:
        return self.label or self.id


class Alert(models.Model):
    """Maps to `public.alerts` (live ticker alerts)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.TextField()
    href = models.TextField()
    stream = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "alerts"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
