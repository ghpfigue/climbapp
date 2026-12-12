from django.conf import settings
from django.contrib.auth import SESSION_KEY, authenticate, get_user_model, login as start_session, logout as end_session
from django.contrib.sessions.models import Session
from django.db import transaction
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from redis.exceptions import RedisError
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.exceptions import APIException, NotAuthenticated, Throttled
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .authentication import CookieSessionAuthentication
from .login_limit import reserve_login_attempt


class CsrfTokenSerializer(serializers.Serializer):
    csrf_token = serializers.CharField()


class CredentialsSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, trim_whitespace=False)
    password = serializers.CharField(
        max_length=settings.AUTH_PASSWORD_MAX_LENGTH,
        trim_whitespace=False,
        write_only=True,
    )


class AccountDeletionSerializer(serializers.Serializer):
    password = serializers.CharField(
        max_length=settings.AUTH_PASSWORD_MAX_LENGTH,
        trim_whitespace=False,
        write_only=True,
    )


class SessionUserSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()


class LoginResponseSerializer(CsrfTokenSerializer):
    user = SessionUserSerializer()


class ErrorDetailSerializer(serializers.Serializer):
    detail = serializers.CharField()


class LoginUnavailable(APIException):
    status_code = 503
    default_detail = "Login is temporarily unavailable."


CSRF_HEADER = OpenApiParameter(
    "X-CSRFToken",
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="Token from GET /api/auth/csrf or the latest successful login.",
)


@extend_schema(
    summary="Get a CSRF token and set the CSRF cookie",
    responses={200: CsrfTokenSerializer},
)
@never_cache
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def csrf(request):
    return Response({"csrf_token": get_token(request)})


@extend_schema(
    summary="Start a session and rotate the CSRF token",
    parameters=[
        CSRF_HEADER,
        OpenApiParameter(
            "Retry-After",
            int,
            OpenApiParameter.HEADER,
            response=[429],
            description="Seconds before the next login attempt is allowed.",
        ),
    ],
    request=CredentialsSerializer,
    responses={
        200: LoginResponseSerializer,
        400: OpenApiTypes.OBJECT,
        401: ErrorDetailSerializer,
        403: ErrorDetailSerializer,
        429: ErrorDetailSerializer,
        503: ErrorDetailSerializer,
    },
)
@never_cache
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    CookieSessionAuthentication().enforce_csrf(request)
    credentials = CredentialsSerializer(data=request.data)
    credentials.is_valid(raise_exception=True)

    try:
        retry_after = reserve_login_attempt(request.META.get("REMOTE_ADDR", ""))
    except RedisError as exc:
        raise LoginUnavailable() from exc
    if retry_after:
        raise Throttled(wait=retry_after)

    user = authenticate(request, **credentials.validated_data)
    if user is None:
        return Response(
            {"detail": "Invalid credentials."},
            status=401,
            headers={"WWW-Authenticate": CookieSessionAuthentication.challenge},
        )

    start_session(request, user)
    return Response({"user": SessionUserSerializer(user).data, "csrf_token": get_token(request)})


@extend_schema(
    summary="Get the authenticated user",
    responses={200: SessionUserSerializer, 401: ErrorDetailSerializer},
)
@never_cache
@api_view(["GET"])
def me(request):
    return Response(SessionUserSerializer(request.user).data)


@extend_schema(
    summary="End the current session",
    parameters=[CSRF_HEADER],
    request=None,
    responses={204: None, 401: ErrorDetailSerializer, 403: ErrorDetailSerializer},
)
@never_cache
@api_view(["POST"])
def logout(request):
    end_session(request)
    return Response(status=204)


@extend_schema(
    summary="Delete the authenticated account and its personal data",
    parameters=[CSRF_HEADER],
    request=AccountDeletionSerializer,
    responses={204: None, 400: OpenApiTypes.OBJECT, 401: ErrorDetailSerializer, 403: ErrorDetailSerializer},
)
@never_cache
@api_view(["POST"])
def delete_account(request):
    confirmation = AccountDeletionSerializer(data=request.data)
    confirmation.is_valid(raise_exception=True)

    user_model = get_user_model()
    with transaction.atomic():
        try:
            user = user_model.objects.select_for_update().get(pk=request.user.pk)
        except user_model.DoesNotExist as exc:
            raise NotAuthenticated() from exc
        if not user.check_password(confirmation.validated_data["password"]):
            raise serializers.ValidationError({"password": ["Incorrect password."]})

        # Django stores the user ID in the encoded session payload, without a foreign key.
        user_id = user._meta.pk.value_to_string(user)
        session_keys = [
            session.pk
            for session in Session.objects.only("session_data").iterator()
            if session.get_decoded().get(SESSION_KEY) == user_id
        ]
        Session.objects.filter(pk__in=session_keys).delete()
        user.delete()

    end_session(request)
    return Response(status=204)
