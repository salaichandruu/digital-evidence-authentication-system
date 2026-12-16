from django.urls import path
from .views import AdminDashboardView, InvestigatorDashboardView

urlpatterns = [
    path("admin/", AdminDashboardView.as_view(), name="dashboard-admin"),
    path("investigator/", InvestigatorDashboardView.as_view(), name="dashboard-investigator"),
]
