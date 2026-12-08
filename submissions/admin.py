from django.contrib import admin
from .models import (
    ClubActivity,
    EventReport,
    ExamNotification,
    JobVacancy,
    NssActivity,
    ReportReviewHistory,
    ScholarshipFellowship,
    SportsAchievement,
)


@admin.register(ReportReviewHistory)
class ReportReviewHistoryAdmin(admin.ModelAdmin):
    list_display = ("module_type", "action", "from_status", "to_status", "actor_name", "created_at")
    list_filter = ("module_type", "action", "actor_role")
    search_fields = ("actor_name", "actor_email", "notes")


admin.site.register(JobVacancy)
admin.site.register(ExamNotification)
admin.site.register(ScholarshipFellowship)
admin.site.register(EventReport)
admin.site.register(SportsAchievement)
admin.site.register(NssActivity)
admin.site.register(ClubActivity)
