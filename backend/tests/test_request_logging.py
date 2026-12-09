import io
import json
import logging
from uuid import UUID

import pytest
from django.http import JsonResponse
from django.urls import path

from config.structured_logging import JSONFormatter


logger = logging.getLogger(__name__)


def log_payload(request, identifier):
    logger.info("Profile event", extra={"payload": json.loads(request.body)})
    return JsonResponse({"ok": True}, status=201)


urlpatterns = [path("test/profile/<str:identifier>", log_payload)]


@pytest.fixture
def log_output(monkeypatch):
    stream = io.StringIO()
    handler = next(h for h in logging.getLogger().handlers if isinstance(h.formatter, JSONFormatter))
    monkeypatch.setattr(handler, "stream", stream)
    return stream


@pytest.mark.django_db
def test_request_logs_pseudonym_and_redacts_nested_payload(
    client, django_user_model, log_output, settings,
):
    settings.ROOT_URLCONF = __name__
    user = django_user_model.objects.create(username="private-user")
    client.force_login(user)

    payload = {
        "source": "profile",
        "details": [{"lesiones": "private-injury", "body_measurements": "private-size"}],
        "Nutrición": {"note": "private-diet"},
    }
    for request_id in ("test-request-1", "test-request-2"):
        response = client.post(
            "/test/profile/private-path?note=private-query",
            payload,
            content_type="application/json",
            headers={"X-Request-ID": request_id},
        )
        assert response.status_code == 201
        assert response["X-Request-ID"] == request_id

    output = log_output.getvalue()
    assert "private-" not in output
    events = [json.loads(line) for line in output.splitlines()]
    first, second = [event for event in events if event["message"] == "Request completed"]
    assert first["user_id"] == second["user_id"]
    assert len(first["user_id"]) == 64
    assert first["user_id"] != str(user.pk)
    assert first["request_id"] == "test-request-1"
    assert second["request_id"] == "test-request-2"
    assert first["route"] == "/test/profile/<str:identifier>"
    assert first["method"] == "POST"
    assert first["status_code"] == 201
    assert first["latency_ms"] >= 0
    profile_event = next(event for event in events if event["message"] == "Profile event")
    assert profile_event["request_id"] == "test-request-1"
    assert profile_event["payload"] == {
        "source": "profile",
        "details": [{"lesiones": "[REDACTED]", "body_measurements": "[REDACTED]"}],
        "Nutrición": "[REDACTED]",
    }


def test_anonymous_request_with_invalid_id_and_unmatched_path(client, log_output):
    response = client.get("/private-path", headers={"X-Request-ID": "invalid id"})
    request_id = response["X-Request-ID"]
    assert UUID(request_id).version == 4
    assert response.status_code == 404

    logger.info("Outside the request")
    output = log_output.getvalue()
    assert "private-path" not in output
    events = [json.loads(line) for line in output.splitlines()]
    event = next(event for event in events if event["message"] == "Request completed")
    assert event["request_id"] == request_id
    assert event["status_code"] == 404
    assert event["user_id"] is None
    assert event["route"] is None
    assert events[-1]["request_id"] is None
