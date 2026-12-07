import io
import json
import logging
from uuid import UUID

from fastapi.testclient import TestClient

from app.main import create_app
from app.request_logging import handler


def test_health(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)

    with TestClient(create_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_service_name_from_environment(monkeypatch):
    monkeypatch.setenv("AI_SERVICE_NAME", "ClimbApp AI Test")

    with TestClient(create_app()) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "ClimbApp AI Test"


def test_request_id_is_propagated_to_application_and_access_logs(monkeypatch):
    stream = io.StringIO()
    monkeypatch.setattr(handler, "stream", stream)
    app = create_app()
    logger = logging.getLogger("app.test")

    @app.get("/test/{identifier}")
    def endpoint(identifier: str):
        logger.info("Processing request")
        return {"ok": True}

    with TestClient(app) as client:
        response = client.get(
            "/test/private-path?note=private-query",
            headers={"X-Request-ID": "backend-request-42"},
        )
        missing = client.get("/private-path")

    assert response.headers["X-Request-ID"] == "backend-request-42"
    generated_id = missing.headers["X-Request-ID"]
    assert UUID(generated_id).version == 4
    output = stream.getvalue()
    assert "private-" not in output
    processing, access, unmatched = [json.loads(line) for line in output.splitlines()]
    assert processing["request_id"] == access["request_id"] == "backend-request-42"
    assert access["route"] == "/test/{identifier}"
    assert access["status_code"] == response.status_code == 200
    assert access["latency_ms"] >= 0
    assert unmatched["request_id"] == generated_id
    assert unmatched["route"] is None
    assert unmatched["status_code"] == missing.status_code == 404
