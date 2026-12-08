import uuid
from django.db import models
from thecampuzvox.db_fields import TextArrayField


class Institution(models.Model):
    """Maps to `public.institutions` (public campus directory)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.TextField()
    slug = models.TextField(unique=True)
    district = models.TextField()
    autonomous = models.BooleanField(default=False)
    naac_grade = models.TextField(null=True, blank=True)
    cover_image = models.TextField(null=True, blank=True)
    logo_text = models.TextField(null=True, blank=True)
    tagline = models.TextField(null=True, blank=True)
    about = models.TextField(null=True, blank=True)
    established = models.SmallIntegerField(null=True, blank=True)
    placement_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    faculty_ratio = models.TextField(null=True, blank=True)
    hostel = models.BooleanField(default=False)
    hostel_safety = models.JSONField(default=dict, blank=True)
    facilities = models.JSONField(default=list, blank=True)
    faculty = models.JSONField(default=list, blank=True)
    courses = models.JSONField(default=list, blank=True)
    mous = models.JSONField(default=list, blank=True)
    virtual_tour_url = models.TextField(null=True, blank=True)
    apply_url = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "institutions"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.district})"


class CollegeProfile(models.Model):
    """Maps to `public.college_profiles` (onboarding & proofreader verification)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college_name = models.TextField(null=True, blank=True)
    official_college_code = models.TextField(unique=True, null=True, blank=True)
    institution_category = models.TextField(null=True, blank=True)
    affiliating_university = models.TextField(null=True, blank=True)
    affiliating_university_other = models.TextField(null=True, blank=True)
    street_address = models.TextField(null=True, blank=True)
    village_town = models.TextField(null=True, blank=True)
    district = models.TextField(null=True, blank=True)
    pincode = models.TextField(null=True, blank=True)
    principal_director_name = models.TextField(null=True, blank=True)
    official_phone = models.TextField(null=True, blank=True)
    official_email = models.TextField(null=True, blank=True)
    official_website = models.TextField(null=True, blank=True)
    admission_helpline = models.TextField(null=True, blank=True)
    google_maps_url = models.TextField(null=True, blank=True)
    nearest_bus_stand_km = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    nearest_railway_station_km = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    nearest_airport_km = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    naac_grade = models.TextField(null=True, blank=True)
    naac_cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    naac_validity_year = models.TextField(null=True, blank=True)
    nirf_ranking = models.TextField(null=True, blank=True)
    nba_accredited = models.BooleanField(default=False)
    nba_accredited_programmes = models.TextField(null=True, blank=True)
    statutory_approvals = TextArrayField()
    statutory_approvals_other = models.TextField(null=True, blank=True)
    status = models.TextField(default="draft")
    admin_feedback = models.TextField(null=True, blank=True)
    feedback_updated_at = models.DateTimeField(null=True, blank=True)
    created_by = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Proofreader verification fields
    proof_reader_id = models.UUIDField(null=True, blank=True)
    proof_reader_name = models.TextField(null=True, blank=True)
    proof_reader_email = models.TextField(null=True, blank=True)
    proof_reader_notes = models.TextField(null=True, blank=True)
    proofread_at = models.DateTimeField(null=True, blank=True)
    current_reviewer_id = models.UUIDField(null=True, blank=True)
    current_reviewer_name = models.TextField(null=True, blank=True)
    review_checklist = models.JSONField(default=dict, blank=True)
    section_corrections = models.JSONField(default=dict, blank=True)

    class Meta:
        managed = False
        db_table = "college_profiles"
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return self.college_name or str(self.id)


class CollegeCourse(models.Model):
    """Maps to `public.college_courses` (1-to-many courses under a college profile)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.ForeignKey(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="courses",
    )
    course_level = models.TextField(null=True, blank=True)
    course_name_specialization = models.TextField(null=True, blank=True)
    department_name = models.TextField(null=True, blank=True)
    duration = models.TextField(null=True, blank=True)
    duration_other = models.TextField(null=True, blank=True)
    academic_pattern = models.TextField(null=True, blank=True)
    total_intake = models.IntegerField(null=True, blank=True)
    merit_seats = models.IntegerField(null=True, blank=True)
    management_seats = models.IntegerField(null=True, blank=True)
    community_sports_disability_seats = models.IntegerField(null=True, blank=True)
    nri_foreign_seats = models.IntegerField(null=True, blank=True)
    eligibility_criteria = models.TextField(null=True, blank=True)
    required_entrance_exams = TextArrayField()
    entrance_exams_other = models.TextField(null=True, blank=True)
    fee_period = models.TextField(null=True, blank=True)
    merit_tuition_fee = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    management_tuition_fee = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    one_time_admission_caution_deposit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_courses"

    def __str__(self) -> str:
        return f"{self.course_name_specialization} ({self.course_level})"


class CollegePlacementDetail(models.Model):
    """Maps to `public.college_placement_details`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.OneToOneField(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="placement_details",
    )
    placement_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    highest_annual_ctc_lpa = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    average_annual_ctc_lpa = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    top_recruiter_companies = models.TextField(null=True, blank=True)
    placement_training_support = TextArrayField()
    internships_industry_ties = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_placement_details"


class CollegeFacility(models.Model):
    """Maps to `public.college_facilities`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.OneToOneField(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="facilities_info",
    )
    total_faculty_members = models.IntegerField(null=True, blank=True)
    faculty_with_phd = models.IntegerField(null=True, blank=True)
    labs_research_centers = models.TextField(null=True, blank=True)
    total_books_volumes = models.IntegerField(null=True, blank=True)
    digital_library_access = models.TextField(null=True, blank=True)
    addon_skill_certification_programs = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_facilities"


class CollegeCampusLife(models.Model):
    """Maps to `public.college_campus_life`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.OneToOneField(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="campus_life",
    )
    boys_hostel_available = models.BooleanField(default=False)
    boys_hostel_capacity = models.IntegerField(null=True, blank=True)
    boys_hostel_monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    girls_hostel_available = models.BooleanField(default=False)
    girls_hostel_capacity = models.IntegerField(null=True, blank=True)
    girls_hostel_monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    transportation = models.TextField(null=True, blank=True)
    sports_cultural_amenities = TextArrayField()
    sports_cultural_other = models.TextField(null=True, blank=True)
    student_organizations = TextArrayField()
    student_organizations_other = models.TextField(null=True, blank=True)
    campus_safety_measures = TextArrayField()
    campus_safety_other = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_campus_life"


class CollegeScholarship(models.Model):
    """Maps to `public.college_scholarships`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.OneToOneField(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="scholarship_info",
    )
    government_scholarships = TextArrayField()
    government_scholarships_other = models.TextField(null=True, blank=True)
    institutional_scholarship_details = models.TextField(null=True, blank=True)
    education_loan_assistance = models.BooleanField(default=False)
    dedicated_bank_desk = models.BooleanField(default=False)
    loan_documentation_support = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_scholarships"


class CollegeMediaAsset(models.Model):
    """Maps to `public.college_media_assets`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    college = models.ForeignKey(
        CollegeProfile,
        on_delete=models.CASCADE,
        db_column="college_id",
        related_name="media_assets",
    )
    asset_type = models.TextField()
    storage_path = models.TextField(null=True, blank=True)
    external_url = models.TextField(null=True, blank=True)
    file_name = models.TextField(null=True, blank=True)
    mime_type = models.TextField(null=True, blank=True)
    file_size_bytes = models.BigIntegerField(null=True, blank=True)
    display_order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "college_media_assets"
        ordering = ["display_order", "created_at"]
