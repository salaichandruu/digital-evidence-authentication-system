from django.db.models import Q
from django.http import FileResponse
from rest_framework import generics, status, views
from rest_framework.response import Response

from apps.accounts.permissions import IsInvestigatorOrAdmin
from apps.custody.models import ChainOfCustody
from apps.custody.services import log_audit, record_custody
from apps.evidence.crypto_service import resolve_safe_media_path
from apps.evidence.models import EvidenceFile
from apps.investigations.models import Investigation
from .models import ForensicReport, generate_report_id
from .pdf_generator import generate_forensic_pdf
from .serializers import ForensicReportSerializer


def _authorized_reports(user):
    qs = ForensicReport.objects.select_related("investigation", "evidence", "generated_by")
    if user.role == "ADMIN":
        return qs
    return qs.filter(
        Q(generated_by=user)
        | Q(investigation__lead_investigator=user)
        | Q(investigation__created_by=user)
    ).distinct()


class ForensicReportListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = ForensicReportSerializer
    filterset_fields = ["investigation", "evidence"]
    search_fields = ["report_id", "title", "investigation__case_id"]

    def get_queryset(self):
        return _authorized_reports(self.request.user)


class ForensicReportGenerateView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        investigation_id = request.data.get("investigation_id")
        evidence_id = request.data.get("evidence_id")
        title = request.data.get("title") or "Digital Forensic Examination Report"
        conclusions = request.data.get("investigator_conclusions", "")

        investigation = Investigation.objects.filter(pk=investigation_id).first()
        if not investigation:
            return Response({"detail": "Investigation not found."}, status=status.HTTP_404_NOT_FOUND)

        if request.user.role != "ADMIN" and (
            investigation.lead_investigator != request.user and investigation.created_by != request.user
        ):
            return Response({"detail": "Access denied for this investigation."}, status=status.HTTP_403_FORBIDDEN)

        evidence = None
        if evidence_id:
            evidence = EvidenceFile.objects.filter(pk=evidence_id, investigation=investigation).first()
            if not evidence:
                return Response({"detail": "Evidence not found in this investigation."}, status=status.HTTP_404_NOT_FOUND)

        report_id = generate_report_id()
        rel_path, summary = generate_forensic_pdf(
            report_id=report_id,
            title=title,
            investigation=investigation,
            evidence=evidence,
            generated_by=request.user,
            investigator_conclusions=conclusions,
        )

        report = ForensicReport.objects.create(
            report_id=report_id,
            investigation=investigation,
            evidence=evidence,
            generated_by=request.user,
            title=title,
            investigator_conclusions=conclusions,
            automated_findings_summary=summary,
            pdf_file_path=rel_path,
        )

        if evidence:
            record_custody(
                evidence=evidence,
                actor=request.user,
                action=ChainOfCustody.Action.REPORT_GENERATED,
                details=f"Generated Forensic PDF Report {report.report_id}.",
                request=request,
            )
        log_audit(
            actor=request.user,
            action="REPORT_GENERATED",
            resource_type="ForensicReport",
            resource_id=report.report_id,
            details={"case_id": investigation.case_id},
            request=request,
        )

        return Response(ForensicReportSerializer(report).data, status=status.HTTP_201_CREATED)


class ForensicReportDownloadView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request, pk):
        report = _authorized_reports(request.user).filter(pk=pk).first()
        if not report:
            return Response({"detail": "Report not found."}, status=status.HTTP_404_NOT_FOUND)
        abs_path = resolve_safe_media_path(report.pdf_file_path)
        if not abs_path.exists():
            return Response({"detail": "PDF file missing on server."}, status=status.HTTP_404_NOT_FOUND)

        inline = request.query_params.get("inline") in ("1", "true")
        disposition = "inline" if inline else "attachment"
        response = FileResponse(open(abs_path, "rb"), content_type="application/pdf")
        response["Content-Disposition"] = f'{disposition}; filename="{report.report_id}.pdf"'
        return response
