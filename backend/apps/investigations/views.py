from django.db.models import Q
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from apps.accounts.permissions import IsInvestigatorOrAdmin
from apps.custody.services import log_audit
from .models import Investigation
from .serializers import InvestigationSerializer


class InvestigationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = InvestigationSerializer
    filterset_fields = ["status", "cybercrime_category", "lead_investigator"]
    search_fields = ["case_id", "title", "description", "suspect_info", "victim_info"]
    ordering_fields = ["created_at", "incident_date", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Investigation.objects.select_related("lead_investigator", "created_by").prefetch_related("evidence_files")
        if user.role == "ADMIN":
            return qs
        return qs.filter(Q(lead_investigator=user) | Q(created_by=user)).distinct()

    def perform_create(self, serializer):
        lead = serializer.validated_data.get("lead_investigator") or self.request.user
        if self.request.user.role != "ADMIN" and lead != self.request.user:
            lead = self.request.user
        case = serializer.save(created_by=self.request.user, lead_investigator=lead)
        log_audit(
            actor=self.request.user,
            action="INVESTIGATION_CREATED",
            resource_type="Investigation",
            resource_id=case.case_id,
            details={"title": case.title, "category": case.cybercrime_category},
            request=self.request,
        )

    def perform_update(self, serializer):
        case = serializer.save()
        log_audit(
            actor=self.request.user,
            action="INVESTIGATION_UPDATED",
            resource_type="Investigation",
            resource_id=case.case_id,
            details={"status": case.status},
            request=self.request,
        )

    def perform_destroy(self, instance):
        if self.request.user.role != "ADMIN":
            raise PermissionDenied("Only administrators can delete investigation cases.")
        case_id = instance.case_id
        instance.delete()
        log_audit(
            actor=self.request.user,
            action="INVESTIGATION_DELETED",
            resource_type="Investigation",
            resource_id=case_id,
            request=self.request,
        )
