"""Tareas compartidas de la plataforma.

Las tareas de dominio viven en ``apps/<contexto>/tasks.py``; este módulo
concentra las tareas de infraestructura, que no pertenecen a un contexto en
particular.
"""

import logging
from datetime import UTC, datetime

from celery import shared_task
from django.conf import settings
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry

logger = logging.getLogger(__name__)

HEARTBEAT_KEY = "climbapp:platform:heartbeat"


def redis_client() -> Redis:
    return Redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=2,
        socket_timeout=2,
        retry=Retry(NoBackoff(), 0),
    )


def read_redis_status() -> dict[str, str]:
    """Informa si Redis responde, tal como lo ve el proceso que ejecuta la tarea."""
    try:
        with redis_client() as client:
            pong = client.ping()
    except RedisError as error:
        logger.warning("Redis no respondió: %s", error)
        return {"redis": "unavailable"}
    return {"redis": "ok" if pong else "unavailable"}


@shared_task(name="climbapp.platform.redis_status")
def redis_status() -> dict[str, str]:
    """Tarea de ejemplo: informa el estado de Redis desde el worker."""
    return read_redis_status()


@shared_task(name="climbapp.platform.heartbeat")
def heartbeat() -> str:
    """Tarea programada: deja registrado el latido de la plataforma en Redis."""
    moment = datetime.now(UTC).isoformat()
    try:
        with redis_client() as client:
            client.set(HEARTBEAT_KEY, moment)
    except RedisError as error:
        logger.warning("No se pudo registrar el latido en Redis: %s", error)
    logger.info("Latido de la plataforma: %s", moment)
    return moment


@shared_task(name="climbapp.platform.daily_summary")
def daily_summary() -> dict[str, str]:
    """Tarea programada diaria: resume el estado de la plataforma."""
    return {"generado": datetime.now(UTC).isoformat(), **read_redis_status()}
