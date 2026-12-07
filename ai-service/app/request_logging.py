import json
import logging
import re
from contextvars import ContextVar
from datetime import UTC, datetime
from sys import stdout
from time import perf_counter
from uuid import uuid4

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Receive, Scope, Send


logger = logging.getLogger(__name__)
request_id_context = ContextVar("request_id", default=None)
REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,128}")


class JSONFormatter(logging.Formatter):
    def format(self, record):
        event = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": request_id_context.get(),
        }
        for field in ("method", "route", "status_code", "latency_ms"):
            if field in record.__dict__:
                event[field] = record.__dict__[field]
        if record.exc_info and record.exc_info[0]:
            event["exception_type"] = record.exc_info[0].__name__
        return json.dumps(event)


handler = logging.StreamHandler(stdout)
handler.setFormatter(JSONFormatter())
app_logger = logging.getLogger("app")
app_logger.addHandler(handler)
app_logger.setLevel(logging.INFO)
app_logger.propagate = False


class RequestLoggingMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming = Headers(scope=scope).get("X-Request-ID", "")
        request_id = incoming if REQUEST_ID_PATTERN.fullmatch(incoming) else uuid4().hex
        token = request_id_context.set(request_id)
        started = perf_counter()
        status_code = 500

        async def send_with_request_id(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                MutableHeaders(scope=message)["X-Request-ID"] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            try:
                logger.info(
                    "Request completed",
                    extra={
                        "method": scope["method"],
                        "route": getattr(scope.get("route"), "path", None),
                        "status_code": status_code,
                        "latency_ms": round((perf_counter() - started) * 1000, 3),
                    },
                )
            finally:
                request_id_context.reset(token)
