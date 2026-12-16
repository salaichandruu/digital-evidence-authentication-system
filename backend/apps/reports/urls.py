from django.urls import path
from .views import (
    ForensicReportDownloadView,
    ForensicReportGenerateView,
    ForensicReportListView,
)

urlpatterns = [
    path("", ForensicReportListView.as_view(), name="report-list"),
    path("generate/", ForensicReportGenerateView.as_view(), name="report-generate"),
    path("<int:pk>/download/", ForensicReportDownloadView.as_view(), name="report-download"),
]
