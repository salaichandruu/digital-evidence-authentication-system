from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import InvestigatorProfile

User = get_user_model()


class InvestigatorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvestigatorProfile
        fields = [
            "badge_number",
            "department",
            "designation",
            "phone",
            "specialization",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class UserSerializer(serializers.ModelSerializer):
    investigator_profile = InvestigatorProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "is_active",
            "investigator_profile",
            "last_login",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "last_login", "created_at", "updated_at"]

    def get_full_name(self, obj) -> str:
        return obj.get_full_name() or obj.username


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    badge_number = serializers.CharField(write_only=True, required=False, allow_blank=True)
    department = serializers.CharField(write_only=True, required=False, default="Cyber Crime Unit")
    designation = serializers.CharField(write_only=True, required=False, default="Digital Forensic Investigator")
    phone = serializers.CharField(write_only=True, required=False, allow_blank=True, default="")
    specialization = serializers.CharField(write_only=True, required=False, default="Digital Forensics")

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "password",
            "badge_number",
            "department",
            "designation",
            "phone",
            "specialization",
        ]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        badge_number = validated_data.pop("badge_number", "")
        department = validated_data.pop("department", "Cyber Crime Unit")
        designation = validated_data.pop("designation", "Digital Forensic Investigator")
        phone = validated_data.pop("phone", "")
        specialization = validated_data.pop("specialization", "Digital Forensics")
        password = validated_data.pop("password")

        user = User(**validated_data)
        user.set_password(password)
        if user.role == User.Role.ADMIN:
            user.is_staff = True
        user.save()

        if not badge_number:
            badge_number = f"INV-{user.id:04d}"
        InvestigatorProfile.objects.create(
            user=user,
            badge_number=badge_number,
            department=department,
            designation=designation,
            phone=phone,
            specialization=specialization,
        )
        return user


class UpdateUserSerializer(serializers.ModelSerializer):
    badge_number = serializers.CharField(write_only=True, required=False)
    department = serializers.CharField(write_only=True, required=False)
    designation = serializers.CharField(write_only=True, required=False)
    phone = serializers.CharField(write_only=True, required=False, allow_blank=True)
    specialization = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "badge_number",
            "department",
            "designation",
            "phone",
            "specialization",
        ]

    def update(self, instance, validated_data):
        profile_fields = ["badge_number", "department", "designation", "phone", "specialization"]
        profile_data = {f: validated_data.pop(f) for f in profile_fields if f in validated_data}

        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.is_staff = instance.role == User.Role.ADMIN
        instance.save()

        if profile_data:
            profile, _ = InvestigatorProfile.objects.get_or_create(
                user=instance,
                defaults={"badge_number": f"INV-{instance.id:04d}"},
            )
            for attr, val in profile_data.items():
                setattr(profile, attr, val)
            profile.save()
        return instance


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def to_internal_value(self, data):
        if isinstance(data, dict) and not data.get(self.username_field) and data.get("email"):
            data = {**data, self.username_field: data["email"]}
        return super().to_internal_value(data)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["role"] = user.role
        return token

    def validate(self, attrs):
        identifier = (attrs.get(self.username_field) or "").strip()
        if identifier:
            matched_user = (
                User.objects.filter(username=identifier).first()
                or User.objects.filter(email__iexact=identifier).first()
            )
            if matched_user:
                attrs[self.username_field] = matched_user.username
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
