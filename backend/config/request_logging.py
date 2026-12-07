import logging
import re
from time import perf_counter
from uuid import uuid4

from django.db import DatabaseError
from django.utils.crypto import salted_hmac

from .structured_logging import request_id_context


logger = logging.getLogger(__name__)
REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,128}")


def pseudonymous_user_id(request):
    user = getattr(request, "user", None)
    try:
        if user is not None and user.is_authenticated:
            return salted_hmac("climbapp.logging.user_id", str(user.pk), algorithm="sha256").hexdigest()
    except DatabaseError:
        # A session lookup for logging must not replace the view's response.
        pass
    return None


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.headers.get("X-Request-ID", "")
        request.request_id = incoming if REQUEST_ID_PATTERN.fullmatch(incoming) else uuid4().hex
        token = request_id_context.set(request.request_id)
        started = perf_counter()
        status_code = 500
        try:
            response = self.get_response(request)
            status_code = response.status_code
            response["X-Request-ID"] = request.request_id
            return response
        finally:
            try:
                match = request.resolver_match
                logger.info(
                    "Request completed",
                    extra={
                        "user_id": pseudonymous_user_id(request),
                        "method": request.method,
                        "route": "/" + match.route.lstrip("/") if match else None,
                        "status_code": status_code,
                        "latency_ms": round((perf_counter() - started) * 1000, 3),
                    },
                )
            finally:
                request_id_context.reset(token)
