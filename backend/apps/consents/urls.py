from django.urls import path

from . import views


urlpatterns = [
    path("consents", views.consent_list, name="consent-list"),
    path("consents/grant", views.consent_grant, name="consent-grant"),
    path("consents/revoke", views.consent_revoke, name="consent-revoke"),
]
