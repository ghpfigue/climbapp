import json
import logging
from collections.abc import Mapping
from contextvars import ContextVar
from datetime import UTC, datetime
from math import isfinite
from unicodedata import normalize


request_id_context = ContextVar("request_id", default=None)

SENSITIVE_FIELDS = {
    "authorization", "cookie", "password", "token", "accesstoken", "refreshtoken",
    "email", "injury", "injuries", "injuryhistory", "lesion", "lesiones",
    "measurement", "measurements", "bodymeasurements", "medida", "medidas",
    "nutrition", "nutricion", "weight", "peso", "height", "altura",
}


def redact_payload(value):
    if isinstance(value, Mapping):
        redacted = {}
        for key, item in value.items():
            if not isinstance(key, str):
                continue
            normalized = "".join(char for char in normalize("NFKD", key.casefold()) if char.isalnum())
            redacted[key] = "[REDACTED]" if normalized in SENSITIVE_FIELDS else redact_payload(item)
        return redacted
    if isinstance(value, (list, tuple)):
        return [redact_payload(item) for item in value]
    if isinstance(value, float) and not isfinite(value):
        return None
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    return "[REDACTED]"


class JSONFormatter(logging.Formatter):
    def format(self, record):
        request = getattr(record, "request", None)
        event = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_context.get() or getattr(request, "request_id", None),
        }
        if request is not None and record.name.startswith(("django.request", "django.security.")):
            event["message"] = "Django request error"
        else:
            event["message"] = record.getMessage()
        for field in ("user_id", "method", "route", "status_code", "latency_ms"):
            if field in record.__dict__:
                event[field] = record.__dict__[field]
        if "payload" in record.__dict__:
            event["payload"] = redact_payload(record.payload)
        if record.exc_info and record.exc_info[0]:
            event["exception_type"] = record.exc_info[0].__name__
        return json.dumps(event)


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"json": {"()": JSONFormatter}},
    "handlers": {
        "json": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "json",
        },
        "discard": {"class": "logging.NullHandler"},
    },
    "root": {"handlers": ["json"], "level": "INFO"},
    "loggers": {
        "django": {"handlers": [], "level": "INFO", "propagate": True},
        "django.server": {"handlers": ["discard"], "propagate": False},
        "django.db.backends": {"level": "WARNING"},
    },
}
