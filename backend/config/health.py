from django.conf import settings
from django.db import DatabaseError, connection
from drf_spectacular.utils import extend_schema
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry
from rest_framework import serializers, status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


HEALTH_STATES = ["ok", "unavailable"]


class HealthResponseSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=HEALTH_STATES)
    database = serializers.ChoiceField(choices=HEALTH_STATES)
    redis = serializers.ChoiceField(choices=HEALTH_STATES)


def database_is_available():
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)
    except DatabaseError:
        return False


def redis_is_available():
    try:
        with Redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=1,
            socket_timeout=1,
            retry=Retry(NoBackoff(), 0),
        ) as client:
            return client.ping()
    except RedisError:
        return False


@extend_schema(
    summary="Check PostgreSQL and Redis readiness",
    responses={200: HealthResponseSerializer, 503: HealthResponseSerializer},
)
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    database_available = database_is_available()
    redis_available = redis_is_available()
    ready = database_available and redis_available
    return Response(
        {
            "status": "ok" if ready else "unavailable",
            "database": "ok" if database_available else "unavailable",
            "redis": "ok" if redis_available else "unavailable",
        },
        status=status.HTTP_200_OK if ready else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
