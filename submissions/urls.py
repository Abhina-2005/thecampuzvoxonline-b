from django.urls import path
from .views import (
    ModuleSubmissionDetailView,
    ModuleSubmissionListCreateView,
    ModuleSubmissionTransitionView,
    UnifiedSubmissionsView,
)

urlpatterns = [
    path("unified/", UnifiedSubmissionsView.as_view(), name="submissions-unified"),
    path("<str:module_type>/", ModuleSubmissionListCreateView.as_view(), name="submissions-list-create"),
    path("<str:module_type>/<uuid:item_id>/", ModuleSubmissionDetailView.as_view(), name="submissions-detail"),
    path(
        "<str:module_type>/<uuid:item_id>/transition/",
        ModuleSubmissionTransitionView.as_view(),
        name="submissions-transition",
    ),
]
