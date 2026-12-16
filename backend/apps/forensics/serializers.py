from rest_framework import serializers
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


class CNNPredictionSerializer(serializers.ModelSerializer):
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    original_filename = serializers.CharField(source="evidence.original_filename", read_only=True)
    case_id = serializers.CharField(source="evidence.investigation.case_id", read_only=True)
    investigation_id = serializers.IntegerField(source="evidence.investigation_id", read_only=True)

    class Meta:
        model = CNNPrediction
        fields = "__all__"


class ELAResultSerializer(serializers.ModelSerializer):
    ela_image_url = serializers.SerializerMethodField()

    class Meta:
        model = ELAResult
        fields = "__all__"

    def get_ela_image_url(self, obj) -> str:
        return f"/media/{obj.ela_image_path}" if obj.ela_image_path else ""


class PHashResultSerializer(serializers.ModelSerializer):
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    compared_evidence_code = serializers.CharField(source="compared_evidence.evidence_id", read_only=True, default="")

    class Meta:
        model = PHashResult
        fields = "__all__"


class ImageAnalysisSerializer(serializers.ModelSerializer):
    cnn_prediction = CNNPredictionSerializer(read_only=True)
    ela_result = ELAResultSerializer(read_only=True)
    phash_result = PHashResultSerializer(read_only=True)
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    original_filename = serializers.CharField(source="evidence.original_filename", read_only=True)

    class Meta:
        model = ImageAnalysis
        fields = "__all__"


class ExtractedFrameSerializer(serializers.ModelSerializer):
    frame_image_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    ela_image_url = serializers.SerializerMethodField()

    class Meta:
        model = ExtractedFrame
        fields = "__all__"

    def get_frame_image_url(self, obj) -> str:
        return f"/media/{obj.frame_image_path}" if obj.frame_image_path else ""

    def get_thumbnail_url(self, obj) -> str:
        return f"/media/{obj.thumbnail_path}" if obj.thumbnail_path else ""

    def get_ela_image_url(self, obj) -> str:
        return f"/media/{obj.ela_image_path}" if obj.ela_image_path else ""


class VideoAnalysisSerializer(serializers.ModelSerializer):
    frames = ExtractedFrameSerializer(many=True, read_only=True)
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    original_filename = serializers.CharField(source="evidence.original_filename", read_only=True)

    class Meta:
        model = VideoAnalysis
        fields = "__all__"


class AnomalyResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnomalyResult
        fields = "__all__"


class MetadataAnalysisSerializer(serializers.ModelSerializer):
    anomaly_result = AnomalyResultSerializer(read_only=True)
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    original_filename = serializers.CharField(source="evidence.original_filename", read_only=True)

    class Meta:
        model = MetadataAnalysis
        fields = "__all__"


class EvidenceComparisonSerializer(serializers.ModelSerializer):
    evidence_a_code = serializers.CharField(source="evidence_a.evidence_id", read_only=True)
    evidence_b_code = serializers.CharField(source="evidence_b.evidence_id", read_only=True)
    evidence_a_name = serializers.CharField(source="evidence_a.original_filename", read_only=True)
    evidence_b_name = serializers.CharField(source="evidence_b.original_filename", read_only=True)

    class Meta:
        model = EvidenceComparison
        fields = "__all__"
