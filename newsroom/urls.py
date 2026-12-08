from django.urls import path
from .views import AdSlotListView, AlertListCreateView, EpaperListView, PostDetailView, PostListCreateView

urlpatterns = [
    path("posts/", PostListCreateView.as_view(), name="news-post-list"),
    path("posts/<str:slug_or_id>/", PostDetailView.as_view(), name="news-post-detail"),
    path("epapers/", EpaperListView.as_view(), name="news-epaper-list"),
    path("ads/", AdSlotListView.as_view(), name="news-ad-list"),
    path("alerts/", AlertListCreateView.as_view(), name="news-alert-list"),
]
