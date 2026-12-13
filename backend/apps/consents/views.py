from django.views.decorators.cache import never_cache
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.identity.views import CSRF_HEADER, ErrorDetailSerializer

from .models import Consent, ConsentStatus, ConsentType
from .notices import CURRENT_NOTICES
from .services import ConsentVersionChanged, grant_consent, list_consents, revoke_consent


class ConsentTypeSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=ConsentType.choices)


class GrantConsentSerializer(ConsentTypeSerializer):
    version = serializers.IntegerField(min_value=1)


class ConsentStateSerializer(ConsentTypeSerializer):
    current_version = serializers.IntegerField(min_value=1)
    text = serializers.CharField()
    status = serializers.ChoiceField(choices=[("not_granted", "Not granted"), *ConsentStatus.choices])
    granted_version = serializers.IntegerField(min_value=1, allow_null=True)
    granted_at = serializers.DateTimeField(allow_null=True)
    status_changed_at = serializers.DateTimeField(allow_null=True)


def _state(consent_type: str, consent: Consent | None) -> dict:
    notice = CURRENT_NOTICES[consent_type]
    return {
        "type": consent_type,
        "current_version": notice.version,
        "text": notice.text,
        "status": consent.status if consent else "not_granted",
        "granted_version": consent.version if consent else None,
        "granted_at": consent.granted_at if consent else None,
        "status_changed_at": consent.status_changed_at if consent else None,
    }


@extend_schema(
    summary="Get the current consent notices and the athlete's consent states",
    responses={200: ConsentStateSerializer(many=True), 401: ErrorDetailSerializer},
)
@never_cache
@api_view(["GET"])
def consent_list(request):
    records = list_consents(request.user)
    states = [_state(consent_type, records.get(consent_type)) for consent_type in CURRENT_NOTICES]
    return Response(ConsentStateSerializer(states, many=True).data)


@extend_schema(
    summary="Grant consent to the displayed version of a notice",
    parameters=[CSRF_HEADER],
    request=GrantConsentSerializer,
    responses={
        200: ConsentStateSerializer,
        400: OpenApiTypes.OBJECT,
        401: ErrorDetailSerializer,
        403: ErrorDetailSerializer,
        409: ErrorDetailSerializer,
    },
)
@never_cache
@api_view(["POST"])
def consent_grant(request):
    payload = GrantConsentSerializer(data=request.data)
    payload.is_valid(raise_exception=True)
    consent_type = payload.validated_data["type"]
    try:
        consent = grant_consent(request.user, consent_type, payload.validated_data["version"])
    except ConsentVersionChanged:
        return Response({"detail": "The consent notice version has changed. Fetch the current notice."}, status=409)
    return Response(ConsentStateSerializer(_state(consent_type, consent)).data)


@extend_schema(
    summary="Revoke consent for a purpose",
    parameters=[CSRF_HEADER],
    request=ConsentTypeSerializer,
    responses={
        200: ConsentStateSerializer,
        400: OpenApiTypes.OBJECT,
        401: ErrorDetailSerializer,
        403: ErrorDetailSerializer,
    },
)
@never_cache
@api_view(["POST"])
def consent_revoke(request):
    payload = ConsentTypeSerializer(data=request.data)
    payload.is_valid(raise_exception=True)
    consent_type = payload.validated_data["type"]
    consent = revoke_consent(request.user, consent_type)
    return Response(ConsentStateSerializer(_state(consent_type, consent)).data)
