import uuid
from django.db import models
from thecampuzvox.db_fields import TextArrayField


class WorkflowSubmissionBase(models.Model):
    """Shared workflow, audit, and 3-level proofreading columns across all 7 submission modules."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.TextField(default="draft")
    created_by = models.UUIDField(null=True, blank=True)
    created_by_name = models.TextField(null=True, blank=True)
    created_by_email = models.TextField(null=True, blank=True)
    updated_by = models.UUIDField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.UUIDField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.UUIDField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    admin_review_notes = models.TextField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Proofreader & reviewer columns added in 20261120000000
    proof_reader_id = models.UUIDField(null=True, blank=True)
    proof_reader_name = models.TextField(null=True, blank=True)
    proof_reader_email = models.TextField(null=True, blank=True)
    proof_reader_notes = models.TextField(null=True, blank=True)
    proofread_at = models.DateTimeField(null=True, blank=True)
    current_reviewer_id = models.UUIDField(null=True, blank=True)
    current_reviewer_name = models.TextField(null=True, blank=True)
    review_checklist = models.JSONField(default=dict, blank=True)
    section_corrections = models.JSONField(default=dict, blank=True)
    review_history = models.JSONField(default=list, blank=True)

    class Meta:
        abstract = True


class JobVacancy(WorkflowSubmissionBase):
    """Maps to `public.job_vacancies`."""

    employment_sector = models.TextField(null=True, blank=True)
    industry_focus = models.TextField(null=True, blank=True)
    organization_name = models.TextField(null=True, blank=True)
    job_reference_number = models.TextField(null=True, blank=True)
    job_title = models.TextField(null=True, blank=True)
    work_type = models.TextField(null=True, blank=True)
    openings_count = models.IntegerField(null=True, blank=True)
    openings_text = models.TextField(null=True, blank=True)
    job_location = models.TextField(null=True, blank=True)
    salary_offered_text = models.TextField(null=True, blank=True)
    min_annual_ctc = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    max_annual_ctc = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    notification_date = models.DateField(null=True, blank=True)
    application_start_date = models.DateField(null=True, blank=True)
    application_closing_date = models.DateField(null=True, blank=True)
    interview_selection_date = models.TextField(null=True, blank=True)
    min_education_qualification = models.TextField(null=True, blank=True)
    required_experience = models.TextField(null=True, blank=True)
    mandatory_skills = models.TextField(null=True, blank=True)
    age_limit = models.TextField(null=True, blank=True)
    job_description = models.TextField(null=True, blank=True)
    selection_process = TextArrayField()
    application_mode = models.TextField(null=True, blank=True)
    apply_online_url = models.TextField(null=True, blank=True)
    resume_email = models.TextField(null=True, blank=True)
    official_notification_pdf_url = models.TextField(null=True, blank=True)
    company_logo_url = models.TextField(null=True, blank=True)
    job_poster_url = models.TextField(null=True, blank=True)
    contact_phone = models.TextField(null=True, blank=True)
    company_website_url = models.TextField(null=True, blank=True)
    tag_badges = TextArrayField()
    source_type = models.TextField(null=True, blank=True)
    source_newspaper = models.TextField(null=True, blank=True)
    newspaper_publication_date = models.DateField(null=True, blank=True)
    original_newspaper_image_path = models.TextField(null=True, blank=True)
    extracted_source_excerpt = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "job_vacancies"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.job_title or str(self.id)


class ExamNotification(WorkflowSubmissionBase):
    """Maps to `public.exam_notifications`."""

    exam_category = models.TextField(null=True, blank=True)
    exam_name = models.TextField(null=True, blank=True)
    conducting_authority = models.TextField(null=True, blank=True)
    notification_code = models.TextField(null=True, blank=True)
    target_candidate_level = models.TextField(null=True, blank=True)
    eligible_disciplines = models.TextField(null=True, blank=True)
    min_eligibility_criteria = models.TextField(null=True, blank=True)
    age_limit_relaxation = models.TextField(null=True, blank=True)
    exam_purposes = TextArrayField()
    notification_date = models.DateField(null=True, blank=True)
    application_start_date = models.DateField(null=True, blank=True)
    application_closing_date = models.DateField(null=True, blank=True)
    fee_payment_last_date = models.DateField(null=True, blank=True)
    correction_window_start_date = models.DateField(null=True, blank=True)
    correction_window_end_date = models.DateField(null=True, blank=True)
    admit_card_date_text = models.TextField(null=True, blank=True)
    exam_start_date = models.DateField(null=True, blank=True)
    exam_end_date = models.DateField(null=True, blank=True)
    result_expected_date_text = models.TextField(null=True, blank=True)
    exam_mode = models.TextField(null=True, blank=True)
    exam_pattern_duration = models.TextField(null=True, blank=True)
    marking_scheme = models.TextField(null=True, blank=True)
    exam_centers_cities = models.TextField(null=True, blank=True)
    syllabus_pdf_url = models.TextField(null=True, blank=True)
    general_obc_fee = models.TextField(null=True, blank=True)
    sc_st_pwd_fee = models.TextField(null=True, blank=True)
    payment_modes = TextArrayField()
    apply_online_url = models.TextField(null=True, blank=True)
    official_bulletin_url = models.TextField(null=True, blank=True)
    official_website_url = models.TextField(null=True, blank=True)
    exam_helpline_contacts = models.TextField(null=True, blank=True)
    notification_poster_url = models.TextField(null=True, blank=True)
    tag_badges = TextArrayField()

    class Meta:
        managed = False
        db_table = "exam_notifications"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.exam_name or str(self.id)


class ScholarshipFellowship(WorkflowSubmissionBase):
    """Maps to `public.scholarship_fellowships`."""

    program_type = models.TextField(null=True, blank=True)
    category_focus = models.TextField(null=True, blank=True)
    scheme_name = models.TextField(null=True, blank=True)
    funding_agency = models.TextField(null=True, blank=True)
    scheme_code = models.TextField(null=True, blank=True)
    target_academic_level = models.TextField(null=True, blank=True)
    eligible_disciplines = models.TextField(null=True, blank=True)
    min_qualifications_cut_off = models.TextField(null=True, blank=True)
    family_annual_income_limit = models.TextField(null=True, blank=True)
    age_limit_relaxation = models.TextField(null=True, blank=True)
    special_category_focus = TextArrayField()
    benefit_type = models.TextField(null=True, blank=True)
    amount_financial_benefit = models.TextField(null=True, blank=True)
    duration_tenure = models.TextField(null=True, blank=True)
    additional_amenities = TextArrayField()
    notification_date = models.DateField(null=True, blank=True)
    application_start_date = models.DateField(null=True, blank=True)
    application_closing_date = models.DateField(null=True, blank=True)
    interview_selection_date = models.TextField(null=True, blank=True)
    application_mode = models.TextField(null=True, blank=True)
    required_documents = models.TextField(null=True, blank=True)
    selection_process = models.TextField(null=True, blank=True)
    apply_online_url = models.TextField(null=True, blank=True)
    guidelines_brochure_pdf_url = models.TextField(null=True, blank=True)
    official_website_url = models.TextField(null=True, blank=True)
    banner_image_url = models.TextField(null=True, blank=True)
    tag_badges = TextArrayField()

    class Meta:
        managed = False
        db_table = "scholarship_fellowships"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.scheme_name or str(self.id)


class EventReport(WorkflowSubmissionBase):
    """Maps to `public.event_reports`."""

    reporter_name = models.TextField(null=True, blank=True)
    reporter_id = models.TextField(null=True, blank=True)
    college_name = models.TextField(null=True, blank=True)
    college_location = models.TextField(null=True, blank=True)
    organizing_department = models.TextField(null=True, blank=True)
    organizing_department_other = models.TextField(null=True, blank=True)
    event_title = models.TextField(null=True, blank=True)
    event_category = models.TextField(null=True, blank=True)
    event_level = models.TextField(null=True, blank=True)
    event_mode = models.TextField(null=True, blank=True)
    event_start_date = models.DateField(null=True, blank=True)
    event_end_date = models.DateField(null=True, blank=True)
    start_time = models.TextField(null=True, blank=True)
    end_time = models.TextField(null=True, blank=True)
    venue_hall_name = models.TextField(null=True, blank=True)
    venue_name = models.TextField(null=True, blank=True)
    welcome_speech_by = models.TextField(null=True, blank=True)
    presided_by = models.TextField(null=True, blank=True)
    inaugurated_by = models.TextField(null=True, blank=True)
    keynote_speakers = models.TextField(null=True, blank=True)
    faculty_coordinators = models.TextField(null=True, blank=True)
    student_coordinators = models.TextField(null=True, blank=True)
    vote_of_thanks_by = models.TextField(null=True, blank=True)
    total_participants = models.IntegerField(default=0)
    participant_category = models.TextField(null=True, blank=True)
    key_topics_covered = TextArrayField()
    event_outcome = models.TextField(null=True, blank=True)
    brochure_url = models.TextField(null=True, blank=True)
    brochure_poster_url = models.TextField(null=True, blank=True)
    cover_photo_url = models.TextField(null=True, blank=True)
    gallery_photos = TextArrayField()
    photo_gallery_urls = TextArrayField()
    video_url = models.TextField(null=True, blank=True)
    video_clip_url = models.TextField(null=True, blank=True)
    authority_verified = models.BooleanField(default=False)
    authority_verification = models.BooleanField(default=False)
    generated_english_report = models.TextField(null=True, blank=True)
    generated_malayalam_report = models.TextField(null=True, blank=True)
    generated_bilingual_report = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "event_reports"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.event_title or str(self.id)


class SportsAchievement(WorkflowSubmissionBase):
    """Maps to `public.sports_achievements`."""

    reporter_name = models.TextField(null=True, blank=True)
    reporter_id = models.TextField(null=True, blank=True)
    college_name = models.TextField(null=True, blank=True)
    college_district = models.TextField(null=True, blank=True)
    sports_department_club = models.TextField(null=True, blank=True)
    participation_type = models.TextField(default="individual")
    student_names = models.TextField(null=True, blank=True)
    course_year_semester = models.TextField(null=True, blank=True)
    student_profile_photo_url = models.TextField(null=True, blank=True)
    tournament_name = models.TextField(null=True, blank=True)
    sports_discipline = models.TextField(null=True, blank=True)
    event_category = models.TextField(null=True, blank=True)
    competition_level = models.TextField(null=True, blank=True)
    organizing_authority_venue = models.TextField(null=True, blank=True)
    event_start_date = models.DateField(null=True, blank=True)
    event_end_date = models.DateField(null=True, blank=True)
    position_medal_won = models.TextField(null=True, blank=True)
    score_timing_distance = models.TextField(null=True, blank=True)
    award_prize_details = models.TextField(null=True, blank=True)
    coach_director_name = models.TextField(null=True, blank=True)
    action_photo_url = models.TextField(null=True, blank=True)
    podium_photo_url = models.TextField(null=True, blank=True)
    merit_certificate_url = models.TextField(null=True, blank=True)
    video_clip_url = models.TextField(null=True, blank=True)
    authority_verification = models.BooleanField(default=False)
    generated_english_report = models.TextField(null=True, blank=True)
    generated_malayalam_report = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "sports_achievements"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.tournament_name or str(self.id)


class NssActivity(WorkflowSubmissionBase):
    """Maps to `public.nss_activities`."""

    reporter_name = models.TextField(null=True, blank=True)
    reporter_id = models.TextField(null=True, blank=True)
    college_name = models.TextField(null=True, blank=True)
    college_location = models.TextField(null=True, blank=True)
    nss_unit_number = models.TextField(null=True, blank=True)
    activity_title = models.TextField(null=True, blank=True)
    activity_category = models.TextField(null=True, blank=True)
    activity_frequency = models.TextField(null=True, blank=True)
    activity_start_date = models.DateField(null=True, blank=True)
    activity_end_date = models.DateField(null=True, blank=True)
    time_duration = models.TextField(null=True, blank=True)
    venue_location = models.TextField(null=True, blank=True)
    total_volunteers_participated = models.IntegerField(default=50)
    faculty_officer_in_charge = models.TextField(null=True, blank=True)
    student_lead_secretary = models.TextField(null=True, blank=True)
    chief_guest_collaborator = models.TextField(null=True, blank=True)
    activity_summary = models.TextField(null=True, blank=True)
    action_photo_urls = TextArrayField()
    banner_poster_url = models.TextField(null=True, blank=True)
    video_clip_url = models.TextField(null=True, blank=True)
    po_verification = models.BooleanField(default=False)
    generated_english_report = models.TextField(null=True, blank=True)
    generated_malayalam_report = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "nss_activities"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.activity_title or str(self.id)


class ClubActivity(WorkflowSubmissionBase):
    """Maps to `public.club_activities`."""

    reporter_name = models.TextField(null=True, blank=True)
    reporter_id = models.TextField(null=True, blank=True)
    college_name = models.TextField(null=True, blank=True)
    college_location = models.TextField(null=True, blank=True)
    club_name = models.TextField(null=True, blank=True)
    activity_title = models.TextField(null=True, blank=True)
    activity_category = models.TextField(null=True, blank=True)
    activity_scale = models.TextField(null=True, blank=True)
    activity_start_date = models.DateField(null=True, blank=True)
    activity_end_date = models.DateField(null=True, blank=True)
    time_duration = models.TextField(null=True, blank=True)
    venue_hall_name = models.TextField(null=True, blank=True)
    staff_coordinator_name = models.TextField(null=True, blank=True)
    student_president_secretary_name = models.TextField(null=True, blank=True)
    resource_person_judge_guest = models.TextField(null=True, blank=True)
    total_students_participated = models.IntegerField(default=75)
    key_focus_areas = TextArrayField()
    winners_achievement_details = models.TextField(null=True, blank=True)
    banner_poster_url = models.TextField(null=True, blank=True)
    action_photo_urls = TextArrayField()
    video_clip_url = models.TextField(null=True, blank=True)
    faculty_coordinator_verification = models.BooleanField(default=False)
    generated_english_report = models.TextField(null=True, blank=True)
    generated_malayalam_report = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "club_activities"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.activity_title or str(self.id)


class ReportReviewHistory(models.Model):
    """Maps to `public.report_review_history`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_id = models.UUIDField()
    module_type = models.TextField()
    actor = models.ForeignKey(
        "accounts.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="actor_id",
        related_name="review_actions",
    )
    actor_name = models.TextField()
    actor_email = models.TextField(null=True, blank=True)
    actor_role = models.TextField()
    action = models.TextField()
    from_status = models.TextField(null=True, blank=True)
    to_status = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    section_corrections = models.JSONField(default=dict, blank=True)
    checklist = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "report_review_history"
        ordering = ["-created_at"]
