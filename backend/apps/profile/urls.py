from django.urls import path

from .views import (
    AthletePreferencesView,
    AthleteProfileView,
    InjuryDetailView,
    InjuryListView,
)


urlpatterns = [
    path("profile", AthleteProfileView.as_view(), name="athlete-profile"),
    path(
        "profile/preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
    path("profile/injuries", InjuryListView.as_view(), name="injury-list"),
    path(
        "profile/injuries/<int:pk>",
        InjuryDetailView.as_view(),
        name="injury-detail",
    ),
]
