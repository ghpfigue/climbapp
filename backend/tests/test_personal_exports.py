from datetime import timedelta
from time import monotonic, sleep, time
from unittest.mock import patch

import pytest
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from kombu.exceptions import OperationalError
from rest_framework.test import APIClient

from apps.personal_exports import registry
from apps.personal_exports.models import PersonalExport
from apps.personal_exports.tasks import generate_personal_export, purge_expired_exports
from apps.personal_exports.views import DOWNLOAD_LINK_TTL


EXPORTS_URL = "/api/privacy/exports"


@pytest.mark.django_db(transaction=True)
def test_worker_exports_registered_owner_data_and_download_link_expires(
    worker, django_user_model, monkeypatch
):
    athlete = django_user_model.objects.create_user(username="athlete-a", email="a@example.test")
    other = django_user_model.objects.create_user(username="athlete-b", email="b@example.test")

    def export_example_module(owner: AbstractUser) -> object:
        return list(django_user_model.objects.filter(pk=owner.pk).values_list("email", flat=True))

    monkeypatch.setattr(registry, "_exporters", registry._exporters.copy())
    registry.register_exporter("example_module", export_example_module)

    client = APIClient(enforce_csrf_checks=True)
    assert client.post(EXPORTS_URL).status_code == 401
    client.force_login(athlete)
    assert client.post(EXPORTS_URL).status_code == 403
    csrf_token = client.get("/api/auth/csrf").json()["csrf_token"]
    requested = client.post(EXPORTS_URL, headers={"X-CSRFToken": csrf_token})

    assert requested.status_code == 202
    assert requested.json() == {
        "id": requested.json()["id"], "status": "pending", "download_url": None,
    }
    status_url = requested["Location"]
    deadline = monotonic() + 10
    status_response = client.get(status_url)
    while status_response.json()["status"] == "pending" and monotonic() < deadline:
        sleep(0.05)
        status_response = client.get(status_url)

    assert status_response.status_code == 200
    assert status_response.json()["status"] == "ready"
    download_url = status_response.json()["download_url"]
    assert "no-store" in status_response["Cache-Control"]

    another_client = APIClient()
    assert another_client.get(download_url).status_code == 401
    another_client.force_login(other)
    assert another_client.get(status_url).status_code == 404
    assert another_client.get(download_url).status_code == 404

    assert client.get(download_url.split("?")[0]).status_code == 404
    assert client.get(download_url + "invalid").status_code == 404
    download = client.get(download_url)
    assert download.status_code == 200
    assert download["Content-Type"] == "application/json"
    assert download["Content-Disposition"] == 'attachment; filename="climbapp-personal-data.json"'
    assert "no-store" in download["Cache-Control"]
    assert set(download.json()) == {"identity", "example_module"}
    assert download.json()["example_module"] == [athlete.email]
    assert set(download.json()["identity"]) == {
        "id", "username", "first_name", "last_name", "email", "date_joined", "last_login",
    }
    assert download.json()["identity"]["id"] == athlete.pk
    assert download.json()["identity"]["email"] == athlete.email
    assert other.email.encode() not in download.content

    with patch("django.core.signing.time.time", return_value=time() + DOWNLOAD_LINK_TTL.total_seconds() + 1):
        assert client.get(download_url).status_code == 404
        fresh_url = client.get(status_url).json()["download_url"]
        assert client.get(fresh_url).status_code == 200

    PersonalExport.objects.filter(pk=requested.json()["id"]).update(expires_at=timezone.now())
    assert client.get(status_url).status_code == 404
    assert client.get(download_url).status_code == 404
    purge_expired_exports.apply()
    assert not PersonalExport.objects.exists()


@pytest.mark.django_db
def test_export_failure_leaves_no_partial_download(client, django_user_model, monkeypatch):
    owner = django_user_model.objects.create_user(username="athlete")
    client.force_login(owner)
    job = PersonalExport.objects.create(owner=owner, expires_at=timezone.now() + timedelta(hours=1))

    def invalid_export(owner: AbstractUser) -> object:
        return object()

    monkeypatch.setattr(registry, "_exporters", registry._exporters.copy())
    registry.register_exporter("invalid_export", invalid_export)
    generate_personal_export.apply(args=[str(job.pk)])

    job.refresh_from_db()
    assert job.content == ""
    response = client.get(f"{EXPORTS_URL}/{job.pk}")
    assert response.json() == {"id": str(job.pk), "status": "failed", "download_url": None}


@pytest.mark.django_db(transaction=True)
def test_export_request_reports_unavailable_broker(client, django_user_model):
    client.force_login(django_user_model.objects.create_user(username="athlete"))

    with patch.object(generate_personal_export, "delay", side_effect=OperationalError):
        assert client.post(EXPORTS_URL).status_code == 503

    assert not PersonalExport.objects.exists()
