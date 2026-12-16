from rest_framework import generics, status, views
from rest_framework.response import Response

from apps.accounts.permissions import IsInvestigatorOrAdmin
from apps.custody.models import ChainOfCustody, Notification
from apps.custody.services import create_notification, log_audit, record_custody
from apps.evidence.services import decrypt_evidence_bytes
from apps.evidence.views import _get_authorized_evidence_queryset
from .cnn_service import get_cnn_model_info, run_cnn_inference
from .comparison_service import compare_two_evidence_files
from .ela_service import run_ela_on_image_bytes
from .metadata_service import extract_file_metadata, run_isolation_forest_anomaly
from .models import (
    AnomalyResult,
    CNNPrediction,
    ELAResult,
    EvidenceComparison,
    ExtractedFrame,
    ImageAnalysis,
    MetadataAnalysis,
    PHashResult,
    VideoAnalysis,
)
from .phash_service import compare_phashes, compute_phash_from_bytes
from .serializers import (
    CNNPredictionSerializer,
    ELAResultSerializer,
    EvidenceComparisonSerializer,
    ImageAnalysisSerializer,
    MetadataAnalysisSerializer,
    PHashResultSerializer,
    VideoAnalysisSerializer,
)
from .video_service import run_video_forensics


def _get_evidence_or_404(user, evidence_pk):
    if evidence_pk in (None, ""):
        return None
    try:
        pk_int = int(evidence_pk)
    except (TypeError, ValueError):
        return None
    return _get_authorized_evidence_queryset(user).filter(pk=pk_int).first()


class ImageAnalysisCreateView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        quality = int(request.data.get("quality", 90))
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        if evidence.file_category != "IMAGE":
            return Response(
                {"detail": f"Image analysis is not supported for {evidence.file_category} files."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_bytes = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        ela_data = run_ela_on_image_bytes(raw_bytes, quality=quality)
        phash_hex = compute_phash_from_bytes(raw_bytes)
        cnn_data = run_cnn_inference(raw_bytes)

        analysis = ImageAnalysis.objects.create(
            evidence=evidence,
            analyzed_by=request.user,
            status="COMPLETED",
            summary=f"ELA mean={ela_data['mean_error']}, pHash={phash_hex}, CNN={cnn_data['prediction_label']}.",
        )
        ELAResult.objects.create(image_analysis=analysis, evidence=evidence, **ela_data)
        PHashResult.objects.create(
            image_analysis=analysis,
            evidence=evidence,
            phash_value=phash_hex,
            observations=f"Computed 64-bit perceptual hash: {phash_hex}",
        )
        CNNPrediction.objects.create(image_analysis=analysis, evidence=evidence, **cnn_data)

        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Completed Image Forensic Analysis (ELA Q={quality}, pHash={phash_hex}, CNN={cnn_data['prediction_label']}).",
            request=request,
        )
        log_audit(
            actor=request.user,
            action="IMAGE_FORENSIC_ANALYSIS",
            resource_type="EvidenceFile",
            resource_id=evidence.evidence_id,
            details={"cnn": cnn_data["prediction_label"], "ela_mean": ela_data["mean_error"]},
            request=request,
        )

        if cnn_data["prediction_label"] == "POTENTIALLY_MANIPULATED" or len(ela_data["high_variance_regions"]) >= 3:
            create_notification(
                recipient=request.user,
                title=f"Suspicious Image Findings: {evidence.evidence_id}",
                message=f"Forensic analysis of '{evidence.original_filename}' flagged potential anomalies.",
                severity=Notification.Severity.WARNING,
                related_evidence=evidence,
                related_investigation=evidence.investigation,
            )

        return Response(ImageAnalysisSerializer(analysis).data, status=status.HTTP_201_CREATED)


class ELAAnalysisView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        quality = int(request.data.get("quality", 90))
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        if evidence.file_category != "IMAGE":
            return Response({"detail": "ELA is only supported for image files."}, status=status.HTTP_400_BAD_REQUEST)

        raw_bytes = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        ela_data = run_ela_on_image_bytes(raw_bytes, quality=quality)
        ela_rec = ELAResult.objects.create(evidence=evidence, **ela_data)
        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Performed Error Level Analysis (Q={quality}, mean={ela_data['mean_error']}).",
            request=request,
        )
        return Response(ELAResultSerializer(ela_rec).data, status=status.HTTP_201_CREATED)


class PHashAnalysisView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        compared_id = request.data.get("compared_evidence_id")
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        if evidence.file_category != "IMAGE":
            return Response({"detail": "pHash is only supported for image files."}, status=status.HTTP_400_BAD_REQUEST)

        bytes_a = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        phash_a = compute_phash_from_bytes(bytes_a)

        compared_ev = None
        if compared_id:
            compared_ev = _get_evidence_or_404(request.user, compared_id)
            if not compared_ev:
                return Response({"detail": "Compared evidence not found."}, status=status.HTTP_404_NOT_FOUND)
            if compared_ev.file_category != "IMAGE":
                return Response({"detail": "Compared evidence must be an image."}, status=status.HTTP_400_BAD_REQUEST)
            bytes_b = decrypt_evidence_bytes(compared_ev, request.user, request=request, record_custody_event=False)
            phash_b = compute_phash_from_bytes(bytes_b)
            cmp_data = compare_phashes(phash_a, phash_b)
        else:
            cmp_data = {
                "phash_value": phash_a,
                "compared_phash_value": "",
                "hamming_distance": None,
                "similarity_percentage": None,
                "is_visually_similar": False,
                "observations": f"Generated 64-bit perceptual hash: {phash_a}",
            }

        rec = PHashResult.objects.create(evidence=evidence, compared_evidence=compared_ev, **cmp_data)
        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Performed pHash analysis ({cmp_data['observations']}).",
            request=request,
        )
        return Response(PHashResultSerializer(rec).data, status=status.HTTP_201_CREATED)


class CNNAnalysisView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        if not evidence_id:
            return Response({"detail": "evidence_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        if evidence.file_category != "IMAGE":
            return Response({"detail": "CNN image analysis is only supported for image files."}, status=status.HTTP_400_BAD_REQUEST)

        available, _ = get_cnn_model_info()
        if not available:
            return Response(
                {
                    "detail": "CNN model weights are unavailable or not trained. Train the model using backend/ai_models/train_cnn.py before running inference.",
                    "model_status": "MODEL_NOT_TRAINED",
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        raw_bytes = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        cnn_data = run_cnn_inference(raw_bytes)
        if cnn_data.get("model_status") != "TRAINED":
            return Response(
                {
                    "detail": cnn_data.get("disclaimer", "CNN model is unavailable."),
                    "model_status": cnn_data.get("model_status", "MODEL_NOT_TRAINED"),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        rec = CNNPrediction.objects.create(evidence=evidence, **cnn_data)
        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=(
                f"CNN Inference status={cnn_data['model_status']}, "
                f"label={cnn_data['prediction_label']}, confidence={cnn_data['confidence_score']}%."
            ),
            request=request,
        )
        return Response(CNNPredictionSerializer(rec).data, status=status.HTTP_201_CREATED)


class CNNModelStatusView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request):
        available, version = get_cnn_model_info()
        return Response(
            {
                "is_trained": available,
                "status": "TRAINED" if available else "MODEL_NOT_TRAINED",
                "model_version": version,
            }
        )


class VideoAnalysisView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        max_frames = min(16, max(1, int(request.data.get("max_frames", 8))))
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)
        if evidence.file_category != "VIDEO":
            return Response({"detail": "Video analysis is only supported for video files."}, status=status.HTTP_400_BAD_REQUEST)

        raw_bytes = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        vid_data = run_video_forensics(
            raw_bytes,
            evidence_id=evidence.evidence_id,
            extension=evidence.file_extension,
            max_frames=max_frames,
        )
        frames = vid_data.pop("frames")
        analysis = VideoAnalysis.objects.create(evidence=evidence, analyzed_by=request.user, **vid_data)
        for fr in frames:
            ExtractedFrame.objects.create(video_analysis=analysis, **fr)

        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Video forensic analysis completed ({analysis.extracted_frame_count} frames extracted).",
            request=request,
        )
        return Response(VideoAnalysisSerializer(analysis).data, status=status.HTTP_201_CREATED)


class MetadataAnalysisView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        evidence_id = request.data.get("evidence_id")
        evidence = _get_evidence_or_404(request.user, evidence_id)
        if not evidence:
            return Response({"detail": "Evidence not found."}, status=status.HTTP_404_NOT_FOUND)

        raw_bytes = decrypt_evidence_bytes(evidence, request.user, request=request, record_custody_event=True)
        meta_data = extract_file_metadata(evidence, raw_bytes)

        historical = [
            {
                "file_size": m.evidence.file_size,
                "extracted_metadata": m.extracted_metadata,
                "exif_data": m.exif_data,
            }
            for m in MetadataAnalysis.objects.select_related("evidence").order_by("-created_at")[:50]
        ]
        anomaly_data = run_isolation_forest_anomaly(evidence, meta_data, historical)

        meta_rec = MetadataAnalysis.objects.create(
            evidence=evidence,
            analyzed_by=request.user,
            **meta_data,
        )
        AnomalyResult.objects.create(
            metadata_analysis=meta_rec,
            evidence=evidence,
            **anomaly_data,
        )

        record_custody(
            evidence=evidence,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Metadata & Isolation Forest analysis completed (anomaly={anomaly_data['is_anomaly']}).",
            request=request,
        )
        return Response(MetadataAnalysisSerializer(meta_rec).data, status=status.HTTP_201_CREATED)


class EvidenceComparisonView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        ev_a_id = request.data.get("evidence_a_id")
        ev_b_id = request.data.get("evidence_b_id")
        ev_a = _get_evidence_or_404(request.user, ev_a_id)
        ev_b = _get_evidence_or_404(request.user, ev_b_id)
        if not ev_a or not ev_b:
            return Response({"detail": "Both evidence files must exist and be accessible."}, status=status.HTTP_404_NOT_FOUND)

        bytes_a = decrypt_evidence_bytes(ev_a, request.user, request=request, record_custody_event=False)
        bytes_b = decrypt_evidence_bytes(ev_b, request.user, request=request, record_custody_event=False)
        cmp_data = compare_two_evidence_files(ev_a, bytes_a, ev_b, bytes_b)

        rec = EvidenceComparison.objects.create(
            evidence_a=ev_a,
            evidence_b=ev_b,
            compared_by=request.user,
            **cmp_data,
        )
        record_custody(
            evidence=ev_a,
            actor=request.user,
            action=ChainOfCustody.Action.EVIDENCE_ANALYSED,
            details=f"Compared against {ev_b.evidence_id}: {cmp_data['comparison_summary']}",
            request=request,
        )
        return Response(EvidenceComparisonSerializer(rec).data, status=status.HTTP_201_CREATED)


# History list views for frontend pages
class ImageAnalysisListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = ImageAnalysisSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return ImageAnalysis.objects.filter(evidence_id__in=auth_ids).select_related(
            "evidence", "cnn_prediction", "ela_result", "phash_result"
        )


class ELAResultListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = ELAResultSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return ELAResult.objects.filter(evidence_id__in=auth_ids).select_related("evidence")


class PHashResultListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = PHashResultSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return PHashResult.objects.filter(evidence_id__in=auth_ids).select_related("evidence", "compared_evidence")


class CNNPredictionListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = CNNPredictionSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return CNNPrediction.objects.filter(evidence_id__in=auth_ids).select_related(
            "evidence", "evidence__investigation"
        )


class VideoAnalysisListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = VideoAnalysisSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return VideoAnalysis.objects.filter(evidence_id__in=auth_ids).select_related("evidence").prefetch_related("frames")


class MetadataAnalysisListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = MetadataAnalysisSerializer
    filterset_fields = ["evidence"]

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return MetadataAnalysis.objects.filter(evidence_id__in=auth_ids).select_related("evidence", "anomaly_result")


class EvidenceComparisonListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = EvidenceComparisonSerializer

    def get_queryset(self):
        auth_ids = _get_authorized_evidence_queryset(self.request.user).values_list("id", flat=True)
        return EvidenceComparison.objects.filter(evidence_a_id__in=auth_ids).select_related("evidence_a", "evidence_b")
