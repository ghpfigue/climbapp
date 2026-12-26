from django.urls import path

from .views import (
    AthleteGoalDetailView,
    AthleteGoalListView,
    AthletePreferencesView,
    AthleteProfileView,
)


urlpatterns = [
    path("profile", AthleteProfileView.as_view(), name="athlete-profile"),
    path(
        "profile/preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
    path("profile/goals", AthleteGoalListView.as_view(), name="athlete-goal-list"),
    path(
        "profile/goals/<int:pk>",
        AthleteGoalDetailView.as_view(),
        name="athlete-goal-detail",
    ),
]
