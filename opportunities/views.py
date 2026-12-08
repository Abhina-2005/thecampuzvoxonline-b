from __future__ import annotations

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from thecampuzvox.bridge import instance_to_camel
from .models import AdmissionAlert, CampusEvent, Exam, Scholarship, StudyHack, Vacancy


def _simple_list_view(model_cls, root_key: str):
    class _ListView(APIView):
        permission_classes = [AllowAny]

        def get(self, _request):
            return Response({root_key: [instance_to_camel(obj) for obj in model_cls.objects.all()]})

    return _ListView


EventListView = _simple_list_view(CampusEvent, "events")
VacancyListView = _simple_list_view(Vacancy, "vacancies")
ScholarshipListView = _simple_list_view(Scholarship, "scholarships")
ExamListView = _simple_list_view(Exam, "exams")
AdmissionAlertListView = _simple_list_view(AdmissionAlert, "admissionAlerts")
StudyHackListView = _simple_list_view(StudyHack, "studyHacks")
