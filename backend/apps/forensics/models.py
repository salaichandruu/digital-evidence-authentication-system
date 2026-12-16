from django.conf import settings
from django.db import models
from apps.evidence.models import EvidenceFile


class ImageAnalysis(models.Model):
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="image_analyses",
    )
    analyzed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="image_analyses",
    )
    status = models.CharField(max_length=32, default="COMPLETED")
    summary = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "image_analyses"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"ImageAnalysis #{self.id} - {self.evidence.evidence_id}"


class CNNPrediction(models.Model):
    class ModelStatus(models.TextChoices):
        TRAINED = "TRAINED", "Trained Model Inference"
        MODEL_NOT_TRAINED = "MODEL_NOT_TRAINED", "Model Not Trained"

    image_analysis = models.OneToOneField(
        ImageAnalysis,
        on_delete=models.CASCADE,
        related_name="cnn_prediction",
        null=True,
        blank=True,
    )
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="cnn_predictions",
    )
    model_status = models.CharField(
        max_length=32,
        choices=ModelStatus.choices,
        default=ModelStatus.MODEL_NOT_TRAINED,
    )
    model_version = models.CharField(max_length=64, blank=True, default="unavailable")
    prediction_label = models.CharField(max_length=64, blank=True, default="MODEL_NOT_TRAINED")
    confidence_score = models.FloatField(null=True, blank=True)
    raw_score = models.FloatField(null=True, blank=True)
    disclaimer = models.TextField(
        default="Automated CNN inference is an investigative indicator and does not independently prove authenticity or tampering."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "cnn_predictions"
        ordering = ["-created_at"]


class ELAResult(models.Model):
    image_analysis = models.OneToOneField(
        ImageAnalysis,
        on_delete=models.CASCADE,
        related_name="ela_result",
        null=True,
        blank=True,
    )
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="ela_results",
    )
    ela_image_path = models.CharField(max_length=500)
    quality_level = models.PositiveIntegerField(default=90)
    mean_error = models.FloatField(default=0.0)
    max_error = models.FloatField(default=0.0)
    std_error = models.FloatField(default=0.0)
    high_variance_regions = models.JSONField(default=list)
    observations = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ela_results"
        ordering = ["-created_at"]


class PHashResult(models.Model):
    image_analysis = models.OneToOneField(
        ImageAnalysis,
        on_delete=models.CASCADE,
        related_name="phash_result",
        null=True,
        blank=True,
    )
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="phash_results",
    )
    compared_evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="compared_phash_results",
    )
    phash_value = models.CharField(max_length=64, db_index=True)
    compared_phash_value = models.CharField(max_length=64, blank=True, default="")
    hamming_distance = models.IntegerField(null=True, blank=True)
    similarity_percentage = models.FloatField(null=True, blank=True)
    is_visually_similar = models.BooleanField(default=False)
    observations = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "phash_results"
        ordering = ["-created_at"]


class VideoAnalysis(models.Model):
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="video_analyses",
    )
    analyzed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="video_analyses",
    )
    duration_seconds = models.FloatField(default=0.0)
    fps = models.FloatField(default=0.0)
    frame_count = models.IntegerField(default=0)
    width = models.IntegerField(default=0)
    height = models.IntegerField(default=0)
    codec = models.CharField(max_length=32, blank=True, default="")
    extracted_frame_count = models.IntegerField(default=0)
    summary = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "video_analyses"
        ordering = ["-created_at"]


class ExtractedFrame(models.Model):
    video_analysis = models.ForeignKey(
        VideoAnalysis,
        on_delete=models.CASCADE,
        related_name="frames",
    )
    frame_number = models.IntegerField()
    timestamp_seconds = models.FloatField()
    frame_image_path = models.CharField(max_length=500)
    thumbnail_path = models.CharField(max_length=500)
    ela_image_path = models.CharField(max_length=500, blank=True, default="")
    mean_ela_error = models.FloatField(null=True, blank=True)
    cnn_label = models.CharField(max_length=64, blank=True, default="NOT_ANALYZED")
    cnn_confidence = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "extracted_frames"
        ordering = ["frame_number"]


class MetadataAnalysis(models.Model):
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="metadata_analyses",
    )
    analyzed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="metadata_analyses",
    )
    extracted_metadata = models.JSONField(default=dict)
    exif_data = models.JSONField(default=dict)
    file_properties = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "metadata_analyses"
        ordering = ["-created_at"]


class AnomalyResult(models.Model):
    metadata_analysis = models.OneToOneField(
        MetadataAnalysis,
        on_delete=models.CASCADE,
        related_name="anomaly_result",
    )
    evidence = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="anomaly_results",
    )
    algorithm = models.CharField(max_length=64, default="IsolationForest")
    is_anomaly = models.BooleanField(default=False)
    anomaly_score = models.FloatField(default=0.0)
    normal_observations = models.JSONField(default=list)
    unusual_observations = models.JSONField(default=list)
    explanation = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "anomaly_results"
        ordering = ["-created_at"]


class EvidenceComparison(models.Model):
    evidence_a = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="comparisons_as_a",
    )
    evidence_b = models.ForeignKey(
        EvidenceFile,
        on_delete=models.CASCADE,
        related_name="comparisons_as_b",
    )
    compared_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="evidence_comparisons",
    )
    sha256_match = models.BooleanField(default=False)
    phash_similarity = models.FloatField(null=True, blank=True)
    ela_diff_score = models.FloatField(null=True, blank=True)
    metadata_differences = models.JSONField(default=dict)
    video_frame_comparison = models.JSONField(default=dict)
    comparison_summary = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "evidence_comparisons"
        ordering = ["-created_at"]
