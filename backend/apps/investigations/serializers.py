from rest_framework import serializers
from .models import Investigation


class InvestigationSerializer(serializers.ModelSerializer):
    lead_investigator_name = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    evidence_count = serializers.IntegerField(source="evidence_files.count", read_only=True)

    class Meta:
        model = Investigation
        fields = [
            "id",
            "case_id",
            "title",
            "description",
            "cybercrime_category",
            "incident_date",
            "suspect_info",
            "victim_info",
            "status",
            "lead_investigator",
            "lead_investigator_name",
            "created_by",
            "created_by_name",
            "evidence_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "case_id", "created_by", "created_at", "updated_at"]

    def get_lead_investigator_name(self, obj) -> str:
        return obj.lead_investigator.get_full_name() or obj.lead_investigator.username

    def get_created_by_name(self, obj) -> str:
        return obj.created_by.get_full_name() or obj.created_by.username
