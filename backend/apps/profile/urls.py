from django.urls import path

from .views import (
    AthletePreferencesView,
    AthleteProfileView,
    BodyMeasurementView,
    CapabilityMeasurementsView,
    CapabilityProfileView,
    ExercisePreferenceDetailView,
    ExercisePreferenceListView,
)


urlpatterns = [
    path("profile", AthleteProfileView.as_view(), name="athlete-profile"),
    path(
        "profile/preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
    path(
        "profile/exercise-preferences",
        ExercisePreferenceListView.as_view(),
        name="exercise-preference-list",
    ),
    path(
        "profile/exercise-preferences/<int:pk>",
        ExercisePreferenceDetailView.as_view(),
        name="exercise-preference-detail",
    ),
    path(
        "profile/measurements",
        BodyMeasurementView.as_view(),
        name="body-measurements",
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
