import io
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from django.conf import settings
from django.core.management import call_command
from django.db import OperationalError, connection
from drf_spectacular.validation import validate_schema
from redis.exceptions import ConnectionError as RedisConnectionError

OPENAPI_SNAPSHOT_PATH = Path(__file__).resolve().parent.parent / "openapi.json"


@pytest.mark.django_db
def test_health_checks_postgresql_and_redis(client):
    assert settings.SETTINGS_MODULE == "config.settings.test"
    assert connection.vendor == "postgresql"

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "redis": "ok"}


@pytest.mark.django_db
def test_health_reports_redis_failure(client):
    with patch("config.health.Redis.ping", side_effect=RedisConnectionError):
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "ok",
        "redis": "unavailable",
    }


def test_health_reports_database_failure(client):
    with patch("config.health.connection") as database:
        database.cursor.side_effect = OperationalError
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "unavailable",
        "redis": "ok",
    }


def test_schema_returns_valid_openapi_document(client):
    response = client.get("/api/schema", headers={"Accept": "application/json"})

    assert response.status_code == 200
    schema = response.json()
    validate_schema(schema)
    assert schema["openapi"].startswith("3.")
    responses = schema["paths"]["/api/health"]["get"]["responses"]
    assert {"200", "503"} <= responses.keys()


def test_committed_openapi_snapshot_matches_generated_schema():
    buffer = io.StringIO()
    call_command("spectacular", format="openapi-json", validate=True, stdout=buffer)
    generated = json.loads(buffer.getvalue())
    committed = json.loads(OPENAPI_SNAPSHOT_PATH.read_text(encoding="utf-8"))

    assert committed == generated, (
        "backend/openapi.json is out of sync with the generated OpenAPI schema. "
        "Run `npm run generate:api` in frontend/ to update backend/openapi.json and frontend/src/api/schema.ts."
    )
