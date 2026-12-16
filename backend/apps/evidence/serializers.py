from rest_framework import serializers
from .models import EncryptionRecord, EvidenceFile, EvidenceHash


class EvidenceHashSerializer(serializers.ModelSerializer):
    verified_by_name = serializers.SerializerMethodField()

    class Meta:
        model = EvidenceHash
        fields = [
            "algorithm",
            "original_hash",
            "latest_verified_hash",
            "verification_status",
            "last_verified_at",
            "verified_by",
            "verified_by_name",
        ]

    def get_verified_by_name(self, obj) -> str:
        if obj.verified_by:
            return obj.verified_by.get_full_name() or obj.verified_by.username
        return ""


class EncryptionRecordSerializer(serializers.ModelSerializer):
    last_decrypted_by_name = serializers.SerializerMethodField()

    class Meta:
        model = EncryptionRecord
        fields = [
            "algorithm",
            "key_version",
            "encrypted_at",
            "last_decrypted_at",
            "last_decrypted_by_name",
            "decryption_count",
        ]

    def get_last_decrypted_by_name(self, obj) -> str:
        if obj.last_decrypted_by:
            return obj.last_decrypted_by.get_full_name() or obj.last_decrypted_by.username
        return ""


class EvidenceFileSerializer(serializers.ModelSerializer):
    case_id = serializers.CharField(source="investigation.case_id", read_only=True)
    case_title = serializers.CharField(source="investigation.title", read_only=True)
    uploaded_by_name = serializers.SerializerMethodField()
    hash_record = EvidenceHashSerializer(read_only=True)
    encryption_record = EncryptionRecordSerializer(read_only=True)

    class Meta:
        model = EvidenceFile
        fields = [
            "id",
            "evidence_id",
            "investigation",
            "case_id",
            "case_title",
            "uploaded_by",
            "uploaded_by_name",
            "original_filename",
            "file_extension",
            "file_category",
            "mime_type",
            "file_size",
            "is_encrypted",
            "integrity_status",
            "description",
            "hash_record",
            "encryption_record",
            "uploaded_at",
            "updated_at",
        ]

    def get_uploaded_by_name(self, obj) -> str:
        return obj.uploaded_by.get_full_name() or obj.uploaded_by.username
