from django.urls import path
from .views import (
    AuditLogListView,
    ChainOfCustodyListView,
    EvidenceCustodyTimelineView,
    NotificationListView,
    NotificationMarkAllReadView,
    NotificationMarkReadView,
)

urlpatterns = [
    path("", ChainOfCustodyListView.as_view(), name="custody-list"),
    path("evidence/<int:pk>/", EvidenceCustodyTimelineView.as_view(), name="custody-evidence-timeline"),
    path("audit-logs/", AuditLogListView.as_view(), name="audit-logs"),
    path("notifications/", NotificationListView.as_view(), name="notifications-list"),
    path("notifications/<int:pk>/read/", NotificationMarkReadView.as_view(), name="notification-read"),
    path("notifications/mark-all-read/", NotificationMarkAllReadView.as_view(), name="notifications-mark-all-read"),
]
