from rest_framework import generics, status, views
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminRole, IsInvestigatorOrAdmin
from apps.evidence.views import _get_authorized_evidence_queryset
from .models import AuditLog, ChainOfCustody, Notification
from .serializers import AuditLogSerializer, ChainOfCustodySerializer, NotificationSerializer


class ChainOfCustodyListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = ChainOfCustodySerializer
    filterset_fields = ["investigation", "evidence", "action"]
    search_fields = ["evidence__evidence_id", "investigation__case_id", "details", "actor__username"]

    def get_queryset(self):
        auth_ev_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return ChainOfCustody.objects.filter(evidence_id__in=auth_ev_ids).select_related(
            "evidence", "investigation", "actor"
        )


class EvidenceCustodyTimelineView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = ChainOfCustodySerializer
    pagination_class = None

    def get_queryset(self):
        ev_pk = self.kwargs["pk"]
        auth_ev_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return ChainOfCustody.objects.filter(
            evidence_id=ev_pk, evidence_id__in=auth_ev_ids
        ).select_related("evidence", "investigation", "actor")


class AuditLogListView(generics.ListAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AuditLogSerializer
    queryset = AuditLog.objects.select_related("actor").all()
    filterset_fields = ["action", "resource_type"]
    search_fields = ["action", "resource_id", "actor__username"]


class NotificationListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = NotificationSerializer
    filterset_fields = ["is_read", "severity"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user).select_related(
            "related_evidence", "related_investigation"
        )


class NotificationMarkReadView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request, pk):
        notif = Notification.objects.filter(pk=pk, recipient=request.user).first()
        if not notif:
            return Response({"detail": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
        notif.is_read = True
        notif.save(update_fields=["is_read"])
        return Response(NotificationSerializer(notif).data)


class NotificationMarkAllReadView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return Response({"marked_read": updated})
