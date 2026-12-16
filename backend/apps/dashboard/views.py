from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from rest_framework import views
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminRole, IsInvestigatorOrAdmin
from apps.custody.models import ChainOfCustody, Notification
from apps.custody.serializers import ChainOfCustodySerializer
from apps.evidence.models import EvidenceFile
from apps.forensics.cnn_service import get_cnn_model_info
from apps.forensics.models import AnomalyResult, CNNPrediction, ImageAnalysis
from apps.forensics.serializers import ImageAnalysisSerializer
from apps.investigations.models import Investigation
from apps.reports.models import ForensicReport

User = get_user_model()


def _build_dashboard_payload(inv_qs, ev_qs, report_qs, custody_qs, img_qs, cnn_qs, anom_qs):
    total_investigations = inv_qs.count()
    total_evidence = ev_qs.count()
    verified_evidence = ev_qs.filter(integrity_status=EvidenceFile.IntegrityStatus.VERIFIED).count()
    integrity_mismatches = ev_qs.filter(integrity_status=EvidenceFile.IntegrityStatus.MISMATCH).count()
    images_analysed = img_qs.count()
    suspicious_findings = (
        cnn_qs.filter(prediction_label="POTENTIALLY_MANIPULATED").count()
        + anom_qs.filter(is_anomaly=True).count()
        + integrity_mismatches
    )
    reports_generated = report_qs.count()

    status_dist = list(inv_qs.values("status").annotate(count=Count("id")).order_by("status"))
    evidence_type_dist = list(ev_qs.values("file_category").annotate(count=Count("id")).order_by("file_category"))

    recent_activities = ChainOfCustodySerializer(custody_qs[:10], many=True).data
    recent_analyses = ImageAnalysisSerializer(img_qs[:6], many=True).data

    cnn_trained, cnn_version = get_cnn_model_info()

    return {
        "stats": {
            "total_investigations": total_investigations,
            "total_evidence": total_evidence,
            "verified_evidence": verified_evidence,
            "integrity_mismatches": integrity_mismatches,
            "images_analysed": images_analysed,
            "suspicious_findings": suspicious_findings,
            "reports_generated": reports_generated,
        },
        "cnn_model": {
            "is_trained": cnn_trained,
            "status": "TRAINED" if cnn_trained else "MODEL_NOT_TRAINED",
            "version": cnn_version,
        },
        "investigation_status_distribution": status_dist,
        "evidence_type_distribution": evidence_type_dist,
        "recent_activities": recent_activities,
        "recent_forensic_analyses": recent_analyses,
    }


class AdminDashboardView(views.APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        payload = _build_dashboard_payload(
            inv_qs=Investigation.objects.all(),
            ev_qs=EvidenceFile.objects.all(),
            report_qs=ForensicReport.objects.all(),
            custody_qs=ChainOfCustody.objects.select_related("evidence", "investigation", "actor").all(),
            img_qs=ImageAnalysis.objects.select_related("evidence", "cnn_prediction", "ela_result", "phash_result").all(),
            cnn_qs=CNNPrediction.objects.all(),
            anom_qs=AnomalyResult.objects.all(),
        )
        payload["user_stats"] = {
            "total_users": User.objects.count(),
            "active_investigators": User.objects.filter(role="INVESTIGATOR", is_active=True).count(),
            "admins": User.objects.filter(role="ADMIN", is_active=True).count(),
            "unread_notifications": Notification.objects.filter(recipient=request.user, is_read=False).count(),
        }
        return Response(payload)


class InvestigatorDashboardView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request):
        user = request.user
        inv_qs = Investigation.objects.filter(Q(lead_investigator=user) | Q(created_by=user)).distinct()
        ev_qs = EvidenceFile.objects.filter(
            Q(investigation__in=inv_qs) | Q(uploaded_by=user)
        ).distinct()
        ev_ids = ev_qs.values_list("id", flat=True)
        payload = _build_dashboard_payload(
            inv_qs=inv_qs,
            ev_qs=ev_qs,
            report_qs=ForensicReport.objects.filter(Q(investigation__in=inv_qs) | Q(generated_by=user)).distinct(),
            custody_qs=ChainOfCustody.objects.filter(evidence_id__in=ev_ids).select_related(
                "evidence", "investigation", "actor"
            ),
            img_qs=ImageAnalysis.objects.filter(evidence_id__in=ev_ids).select_related(
                "evidence", "cnn_prediction", "ela_result", "phash_result"
            ),
            cnn_qs=CNNPrediction.objects.filter(evidence_id__in=ev_ids),
            anom_qs=AnomalyResult.objects.filter(evidence_id__in=ev_ids),
        )
        payload["unread_notifications"] = Notification.objects.filter(recipient=user, is_read=False).count()
        return Response(payload)
