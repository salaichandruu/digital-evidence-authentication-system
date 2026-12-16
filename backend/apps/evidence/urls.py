from django.urls import path
from .views import (
    EvidenceAnalyseView,
    EvidenceDetailView,
    EvidenceDownloadView,
    EvidenceListView,
    EvidencePreviewView,
    EvidenceUploadView,
    EvidenceVerifyView,
)

urlpatterns = [
    path("", EvidenceListView.as_view(), name="evidence-list"),
    path("upload/", EvidenceUploadView.as_view(), name="evidence-upload"),
    path("<int:pk>/", EvidenceDetailView.as_view(), name="evidence-detail"),
    path("<int:pk>/verify/", EvidenceVerifyView.as_view(), name="evidence-verify"),
    path("<int:pk>/analyse/", EvidenceAnalyseView.as_view(), name="evidence-analyse"),
    path("<int:pk>/download/", EvidenceDownloadView.as_view(), name="evidence-download"),
    path("<int:pk>/preview/", EvidencePreviewView.as_view(), name="evidence-preview"),
]
