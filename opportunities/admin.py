from django.contrib import admin
from .models import (
    AdmissionAlert,
    Application,
    CampusEvent,
    Exam,
    Registration,
    Scholarship,
    StudyHack,
    Vacancy,
)

admin.site.register(CampusEvent)
admin.site.register(Registration)
admin.site.register(Vacancy)
admin.site.register(Application)
admin.site.register(Scholarship)
admin.site.register(Exam)
admin.site.register(AdmissionAlert)
admin.site.register(StudyHack)
