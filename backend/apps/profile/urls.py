from django.urls import path

from .views import (
    AthletePreferencesView,
    AthleteProfileView,
    CapabilityMeasurementsView,
    CapabilityProfileView,
)


urlpatterns = [
    path("profile", AthleteProfileView.as_view(), name="athlete-profile"),
    path(
        "profile/preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
    path(
        "profile/capabilities",
        CapabilityProfileView.as_view(),
        name="capability-profile",
    ),
    path(
        "profile/capabilities/measurements",
        CapabilityMeasurementsView.as_view(),
        name="capability-measurements",
    ),
]
