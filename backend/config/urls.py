from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse
from django.utils.timezone import now
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


# Dynamic Backend Homepage
def home(request):
    endpoints = {
        "admin": "/admin/",
        "swagger": "/api/docs/",
        "schema": "/api/schema/",
        "authentication": "/api/auth/",
        "investigations": "/api/investigations/",
        "evidence": "/api/evidence/",
        "forensics": "/api/forensics/",
        "custody": "/api/custody/",
        "reports": "/api/reports/",
        "dashboard": "/api/dashboard/",
    }

    return JsonResponse({
        "status": "ONLINE",
        "project": "Digital Evidence Authentication System",
        "description": (
            "Integrated SHA-256 and CNN-Based "
            "Digital Evidence Authentication and "
            "Tampering Detection System"
        ),
        "server": "Django REST Framework",
        "database": "MySQL",
        "timestamp": now().isoformat(),
        "message": "Backend API is running successfully",
        "endpoints": {
            key: request.build_absolute_uri(value)
            for key, value in endpoints.items()
        }
    })


urlpatterns = [
    # Homepage
    path("", home, name="home"),

    # Admin
    path("admin/", admin.site.urls),

    # API Documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    # Authentication
    path("api/auth/", include("apps.accounts.urls")),

    # Investigations
    path(
        "api/investigations/",
        include("apps.investigations.urls"),
    ),

    # Evidence Management
    path("api/evidence/", include("apps.evidence.urls")),

    # Forensics
    path("api/forensics/", include("apps.forensics.urls")),

    # Chain of Custody
    path("api/custody/", include("apps.custody.urls")),

    # Reports
    path("api/reports/", include("apps.reports.urls")),

    # Dashboard
    path("api/dashboard/", include("apps.dashboard.urls")),
]


# Media Files
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )