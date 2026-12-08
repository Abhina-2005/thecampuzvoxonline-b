from django.urls import path
from .views import (
    AdmissionAlertListView,
    EventListView,
    ExamListView,
    ScholarshipListView,
    StudyHackListView,
    VacancyListView,
)

urlpatterns = [
    path("events/", EventListView.as_view(), name="opportunities-events"),
    path("vacancies/", VacancyListView.as_view(), name="opportunities-vacancies"),
    path("scholarships/", ScholarshipListView.as_view(), name="opportunities-scholarships"),
    path("exams/", ExamListView.as_view(), name="opportunities-exams"),
    path("admission-alerts/", AdmissionAlertListView.as_view(), name="opportunities-admission-alerts"),
    path("study-hacks/", StudyHackListView.as_view(), name="opportunities-study-hacks"),
]
