from django.db.models import Q
from django.http import HttpResponse
from rest_framework import generics, status, views
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from apps.accounts.permissions import IsInvestigatorOrAdmin
from apps.custody.models import ChainOfCustody
from apps.custody.services import log_audit, record_custody
from apps.investigations.models import Investigation
from .models import EvidenceFile
from .serializers import EvidenceFileSerializer
from .services import (
    decrypt_evidence_bytes,
    store_encrypted_evidence,
    verify_evidence_integrity,
)


def _get_authorized_evidence_queryset(user):
    qs = EvidenceFile.objects.select_related(
        "investigation", "uploaded_by", "hash_record", "encryption_record"
    )
    if user.role == "ADMIN":
        return qs
    return qs.filter(
        Q(investigation__lead_investigator=user)
        | Q(investigation__created_by=user)
        | Q(uploaded_by=user)
    ).distinct()


class EvidenceListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = EvidenceFileSerializer
    filterset_fields = ["investigation", "file_category", "integrity_status"]
    search_fields = ["evidence_id", "original_filename", "investigation__case_id", "description"]
    ordering_fields = ["uploaded_at", "file_size"]

    def get_queryset(self):
        return _get_authorized_evidence_queryset(self.request.user)


class EvidenceUploadView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        investigation_id = request.data.get("investigation")
        if not investigation_id:
            return Response(
                {"investigation": ["Investigation ID is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        investigation = Investigation.objects.filter(pk=investigation_id).first()
        if not investigation:
            return Response(
                {"investigation": ["Investigation not found."]},
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.user.role != "ADMIN" and (
            investigation.lead_investigator != request.user and investigation.created_by != request.user
        ):
            return Response(
                {"detail": "You do not have permission to upload evidence to this investigation."},
                status=status.HTTP_403_FORBIDDEN,
            )

        files = request.FILES.getlist("files") or request.FILES.getlist("file")
        if not files:
            return Response(
                {"files": ["Please provide at least one evidence file."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        description = request.data.get("description", "")
        created_records = []
        errors = []
        for f in files:
            try:
                ev = store_encrypted_evidence(investigation, f, request.user, description=description, request=request)
                created_records.append(ev)
            except ValueError as exc:
                errors.append(str(exc))

        if not created_records and errors:
            return Response({"detail": errors[0], "errors": errors}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "uploaded_count": len(created_records),
                "errors": errors,
                "evidence": EvidenceFileSerializer(created_records, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class EvidenceDetailView(generics.RetrieveAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = EvidenceFileSerializer

    def get_queryset(self):
        return _get_authorized_evidence_queryset(self.request.user)


class EvidenceVerifyView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request, pk):
        evidence = _get_authorized_evidence_queryset(request.user).filter(pk=pk).first()
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        result = verify_evidence_integrity(evidence, request.user, request=request)
        return Response(result, status=status.HTTP_200_OK)


class EvidenceDownloadView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request, pk):
        evidence = _get_authorized_evidence_queryset(request.user).filter(pk=pk).first()
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)

        plaintext = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_DOWNLOADED,
            details=f"Downloaded decrypted evidence '{evidence.original_filename}'.",
            request=request,
        )
        log_audit(
            actor=request.user,
            action="EVIDENCE_DOWNLOADED",
            resource_type="EvidenceFile",
            resource_id=evidence.evidence_id,
            request=request,
        )
        response = HttpResponse(plaintext, content_type=evidence.mime_type)
        response["Content-Disposition"] = f'attachment; filename="{evidence.original_filename}"'
        return response


class EvidencePreviewView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request, pk):
        evidence = _get_authorized_evidence_queryset(request.user).filter(pk=pk).first()
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        plaintext = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=False)
        return HttpResponse(plaintext, content_type=evidence.mime_type)


class EvidenceAnalyseView(views.APIView):
    """Unified analysis dispatcher for POST /api/evidence/{id}/analyse/."""
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request, pk):
        from apps.forensics.views import (
            ImageAnalysisCreateView,
            MetadataAnalysisView,
            VideoAnalysisView,
        )

        evidence = _get_authorized_evidence_queryset(request.user).filter(pk=pk).first()
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)

        # Inject evidence_id into a mutable copy of request.data
        orig_data = request.data
        mutable_data = orig_data.copy() if hasattr(orig_data, "copy") else dict(orig_data)
        mutable_data["evidence_id"] = evidence.pk
        request._full_data = mutable_data

        results = {}
        # Metadata + Isolation Forest applies to all supported file types
        meta_resp = MetadataAnalysisView().post(request)
        results["metadata_analysis"] = meta_resp.data

        if evidence.file_category == "IMAGE":
            img_resp = ImageAnalysisCreateView().post(request)
            results["image_analysis"] = img_resp.data
        elif evidence.file_category == "VIDEO":
            vid_resp = VideoAnalysisView().post(request)
            results["video_analysis"] = vid_resp.data
        else:
            results["note"] = (
                f"Performed integrity & metadata/Isolation Forest analysis for {evidence.file_category} evidence. "
                "CNN image detection is not applicable to this file type."
            )

        return Response(results, status=status.HTTP_200_OK)
