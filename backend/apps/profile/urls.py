from django.urls import path

from .views import AthletePreferencesView


urlpatterns = [
    path(
        "preferences",
        AthletePreferencesView.as_view(),
        name="profile-preferences",
    ),
]
