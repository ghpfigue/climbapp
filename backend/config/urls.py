from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.permissions import AllowAny

from .health import health


urlpatterns = [
    path("api/auth/", include("apps.identity.urls")),
    path("api/", include("apps.consents.urls")),
    path("api/profile/", include("apps.profile.urls")),
    path("api/health", health, name="health"),
    path("api/privacy/", include("apps.personal_exports.urls")),
    path(
        "api/schema",
        SpectacularAPIView.as_view(authentication_classes=[], permission_classes=[AllowAny]),
        name="schema",
    ),
]
