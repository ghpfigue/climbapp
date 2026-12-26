from django.urls import path

from .views import AthletePreferencesView, AthleteProfileView, BodyMeasurementView


urlpatterns = [
    path("profile", AthleteProfileView.as_view(), name="athlete-profile"),
    path(
        "profile/measurements",
        BodyMeasurementView.as_view(),
        name="body-measurements",
    ),
    path(
        "profile/preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
]
