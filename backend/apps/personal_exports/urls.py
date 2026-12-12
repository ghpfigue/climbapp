from django.urls import path

from . import views


urlpatterns = [
    path("exports", views.request_export, name="personal-export-request"),
    path("exports/<uuid:export_id>", views.export_status, name="personal-export-status"),
    path("exports/<uuid:export_id>/download", views.download_export, name="personal-export-download"),
]
