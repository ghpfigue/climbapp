from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.permissions import AllowAny

from .health import health


urlpatterns = [
    path("api/auth/", include("apps.identity.urls")),
    path("api/activity/", include("apps.activity.urls")),
    path("api/audit/", include("apps.identity.audit_urls")),
    path("api/climbing/", include("apps.climbing.urls")),
    path("api/", include("apps.consents.urls")),
    path("api/", include("apps.exercises.urls")),
    path("api/", include("apps.profile.urls")),
    path("api/", include("apps.resources.urls")),
    path("api/schedule/", include("apps.scheduling.urls")),
    path("api/training/", include("apps.training.urls")),
    path("api/health", health, name="health"),
    path("api/privacy/", include("apps.personal_exports.urls")),
    path(
        "api/schema",
        SpectacularAPIView.as_view(authentication_classes=[], permission_classes=[AllowAny]),
        name="schema",
    ),
]
