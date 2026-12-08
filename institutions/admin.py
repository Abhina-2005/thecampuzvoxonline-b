from django.contrib import admin
from .models import (
    CollegeCampusLife,
    CollegeCourse,
    CollegeFacility,
    CollegeMediaAsset,
    CollegePlacementDetail,
    CollegeProfile,
    CollegeScholarship,
    Institution,
)


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "naac_grade", "autonomous", "placement_rate")
    list_filter = ("district", "autonomous", "naac_grade")
    search_fields = ("name", "slug", "district")


@admin.register(CollegeProfile)
class CollegeProfileAdmin(admin.ModelAdmin):
    list_display = ("college_name", "official_college_code", "district", "status", "proof_reader_name", "updated_at")
    list_filter = ("status", "district", "naac_grade")
    search_fields = ("college_name", "official_college_code", "official_email")


admin.site.register(CollegeCourse)
admin.site.register(CollegePlacementDetail)
admin.site.register(CollegeFacility)
admin.site.register(CollegeCampusLife)
admin.site.register(CollegeScholarship)
admin.site.register(CollegeMediaAsset)
