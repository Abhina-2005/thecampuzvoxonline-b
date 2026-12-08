from django.urls import path
from .views import (
    ApprovedCollegesView,
    CollegeOnboardingDetailView,
    CollegeOnboardingListCreateView,
    InstitutionDetailView,
    InstitutionListView,
)

urlpatterns = [
    path("institutions/", InstitutionListView.as_view(), name="institution-list"),
    path("institutions/<str:slug_or_id>/", InstitutionDetailView.as_view(), name="institution-detail"),
    path("colleges/", CollegeOnboardingListCreateView.as_view(), name="college-list-create"),
    path("colleges/approved/", ApprovedCollegesView.as_view(), name="college-approved"),
    path("colleges/<str:id_or_slug>/", CollegeOnboardingDetailView.as_view(), name="college-detail"),
]
