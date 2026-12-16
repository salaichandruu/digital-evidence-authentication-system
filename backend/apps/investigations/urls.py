from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import InvestigationViewSet

router = DefaultRouter()
router.register("", InvestigationViewSet, basename="investigations")

urlpatterns = [
    path("", include(router.urls)),
]
