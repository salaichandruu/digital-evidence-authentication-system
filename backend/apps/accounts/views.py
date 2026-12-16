from django.contrib.auth import get_user_model
from rest_framework import generics, status, views
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.custody.services import log_audit
from .permissions import IsAdminRole, IsInvestigatorOrAdmin
from .serializers import (
    ChangePasswordSerializer,
    CreateUserSerializer,
    CustomTokenObtainPairSerializer,
    UpdateUserSerializer,
    UserSerializer,
)

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            user_data = response.data.get("user") or {}
            user_id = user_data.get("id")
            user = User.objects.filter(id=user_id).first() if user_id else None
            if not user:
                identifier = (request.data.get("username") or request.data.get("email") or "").strip()
                user = (
                    User.objects.filter(username=identifier).first()
                    or User.objects.filter(email__iexact=identifier).first()
                )
            if user:
                log_audit(
                    actor=user,
                    action="USER_LOGIN",
                    resource_type="User",
                    resource_id=str(user.id),
                    details={"username": user.username, "role": user.role},
                    request=request,
                )
        return response


class LogoutView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit(
            actor=request.user,
            action="USER_LOGOUT",
            resource_type="User",
            resource_id=str(request.user.id),
            details={"username": request.user.username},
            request=request,
        )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class ProfileView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        serializer = UpdateUserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        # Non-admins cannot change their own role or active status
        if request.user.role != User.Role.ADMIN:
            serializer.validated_data.pop("role", None)
            serializer.validated_data.pop("is_active", None)
        serializer.save()
        log_audit(
            actor=request.user,
            action="PROFILE_UPDATED",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(views.APIView):
    permission_classes = [IsInvestigatorOrAdmin]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"current_password": ["Current password is incorrect."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        log_audit(
            actor=request.user,
            action="PASSWORD_CHANGED",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class UserListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminRole]
    queryset = User.objects.select_related("investigator_profile").all()
    search_fields = ["username", "email", "first_name", "last_name"]
    filterset_fields = ["role", "is_active"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateUserSerializer
        return UserSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        log_audit(
            actor=request.user,
            action="USER_CREATED",
            resource_type="User",
            resource_id=str(user.id),
            details={"created_username": user.username, "role": user.role},
            request=request,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminRole]
    queryset = User.objects.select_related("investigator_profile").all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UpdateUserSerializer
        return UserSerializer

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        log_audit(
            actor=request.user,
            action="USER_UPDATED",
            resource_type="User",
            resource_id=str(user.id),
            details={"updated_username": user.username, "is_active": user.is_active, "role": user.role},
            request=request,
        )
        return Response(UserSerializer(user).data)


class InvestigatorListView(generics.ListAPIView):
    permission_classes = [IsInvestigatorOrAdmin]
    serializer_class = UserSerializer
    pagination_class = None

    def get_queryset(self):
        return User.objects.filter(is_active=True).select_related("investigator_profile").order_by("username")
