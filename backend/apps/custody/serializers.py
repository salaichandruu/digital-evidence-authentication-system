from rest_framework import serializers
from .models import AuditLog, ChainOfCustody, Notification


class ChainOfCustodySerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()
    actor_role = serializers.CharField(source="actor.role", read_only=True)
    evidence_code = serializers.CharField(source="evidence.evidence_id", read_only=True)
    evidence_filename = serializers.CharField(source="evidence.original_filename", read_only=True)
    case_id = serializers.CharField(source="investigation.case_id", read_only=True)

    class Meta:
        model = ChainOfCustody
        fields = [
            "id",
            "evidence",
            "evidence_code",
            "evidence_filename",
            "investigation",
            "case_id",
            "actor",
            "actor_name",
            "actor_role",
            "action",
            "details",
            "ip_address",
            "previous_record_hash",
            "record_hash",
            "timestamp",
        ]
        read_only_fields = fields

    def get_actor_name(self, obj) -> str:
        return obj.actor.get_full_name() or obj.actor.username


class NotificationSerializer(serializers.ModelSerializer):
    evidence_code = serializers.CharField(source="related_evidence.evidence_id", read_only=True, default="")
    case_id = serializers.CharField(source="related_investigation.case_id", read_only=True, default="")

    class Meta:
        model = Notification
        fields = "__all__"


class AuditLogSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True, default="system")

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_username",
            "action",
            "resource_type",
            "resource_id",
            "details",
            "ip_address",
            "timestamp",
        ]
        read_only_fields = fields
