from rest_framework import serializers
from .models import ForensicReport


class ForensicReportSerializer(serializers.ModelSerializer):
    case_id = serializers.CharField(source="investigation.case_id", read_only=True)
    case_title = serializers.CharField(source="investigation.title", read_only=True)
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True, default="")
    generated_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ForensicReport
        fields = [
            "id",
            "report_id",
            "investigation",
            "case_id",
            "case_title",
            "evidence",
            "evidence_code",
            "generated_by",
            "generated_by_name",
            "title",
            "investigator_conclusions",
            "automated_findings_summary",
            "pdf_file_path",
            "generated_at",
        ]

    def get_generated_by_name(self, obj) -> str:
        return obj.generated_by.get_full_name() or obj.generated_by.username
