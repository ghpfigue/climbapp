import json
import logging
from pathlib import Path

import pytest
import yaml
from celery.contrib.testing.worker import start_worker
from celery.result import EagerResult
from django.conf import settings
from redis import Redis

from config.celery import app
from config.tasks import HEARTBEAT_KEY, heartbeat, redis_status

COMPOSE_FILE = Path(__file__).resolve().parents[2] / "compose.yaml"


@pytest.fixture
def worker():
    root_logger = logging.getLogger()
    handlers = list(root_logger.handlers)
    level = root_logger.level
    propagate = root_logger.propagate
    app.conf.task_always_eager = False
    try:
        with start_worker(app, loglevel="error", perform_ping_check=False) as running_worker:
            yield running_worker
    finally:
        root_logger.handlers = handlers
        root_logger.setLevel(level)
        root_logger.propagate = propagate
        app.conf.task_always_eager = settings.CELERY_TASK_ALWAYS_EAGER


def test_broker_and_result_backend_use_redis():
    assert settings.CELERY_BROKER_URL.startswith("redis://")
    assert settings.CELERY_RESULT_BACKEND.startswith("redis://")


def test_platform_tasks_are_registered_in_the_app():
    assert "climbapp.platform.redis_status" in app.tasks
    assert "climbapp.platform.heartbeat" in app.tasks
    assert "climbapp.platform.daily_summary" in app.tasks


def test_tasks_run_in_eager_mode_in_the_test_environment():
    assert settings.CELERY_TASK_ALWAYS_EAGER is True

    result = heartbeat.delay()

    assert isinstance(result, EagerResult)
    assert result.state == "SUCCESS"
    assert result.get()


def test_beat_schedule_contains_the_platform_tasks():
    schedule = settings.CELERY_BEAT_SCHEDULE

    assert schedule["latido"]["task"] == "climbapp.platform.heartbeat"
    assert schedule["latido"]["schedule"] == 60.0
    assert schedule["resumen-diario"]["task"] == "climbapp.platform.daily_summary"


def test_worker_processes_the_example_task_and_records_the_result(worker):
    result = redis_status.delay()

    assert not isinstance(result, EagerResult)
    assert result.get(timeout=30) == {"redis": "ok"}

    with Redis.from_url(settings.REDIS_URL) as client:
        registro = client.get(app.backend.get_key_for_task(result.id))

    assert registro is not None
    assert json.loads(registro)["status"] == "SUCCESS"
    assert json.loads(registro)["result"] == {"redis": "ok"}


def test_worker_records_the_heartbeat_of_the_scheduled_task(worker):
    result = heartbeat.delay()

    assert not isinstance(result, EagerResult)
    moment = result.get(timeout=30)

    with Redis.from_url(settings.REDIS_URL) as client:
        registrado = client.get(HEARTBEAT_KEY)

    assert registrado is not None
    assert registrado.decode() == moment


def test_compose_defines_healthy_worker_and_beat_services():
    compose = yaml.safe_load(COMPOSE_FILE.read_text())
    services = compose["services"]

    assert "worker" in services
    assert "beat" in services

    for name in ("worker", "beat"):
        healthcheck = services[name]["healthcheck"]["test"]
        assert any(
            "inspect" in str(part) and "ping" in str(part) for part in healthcheck
        )
