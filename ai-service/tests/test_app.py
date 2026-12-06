from fastapi.testclient import TestClient

from app.main import create_app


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
