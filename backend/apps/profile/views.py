from django.db import transaction
from django.utils import translation
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .capabilities import capability_states
from .models import AthleteProfile, BodyMeasurement, CapabilityMeasurement, ExercisePreference
from .serializers import (
    AthletePreferencesSerializer,
    AthleteProfileSerializer,
    BodyMeasurementFiltersSerializer,
    BodyMeasurementSerializer,
    CapabilityMeasurementFiltersSerializer,
    CapabilityMeasurementSerializer,
    CapabilityStateSerializer,
    ExercisePreferenceSerializer,
)


CSRF_HEADER = OpenApiParameter(
    "X-CSRFToken",
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="Token from GET /api/auth/csrf or the latest successful login.",
)

CURRENT_VALUE_RULE = (
    "The value in force of a dimension is the record with the strongest evidence: "
    "measured records first, then self-reported, imported and calculated ones, then "
    "estimated, AI-inferred and unknown ones. Within the same tier the latest date "
    "wins, and on the same date the latest registration wins."
)


class AthleteProfileView(APIView):
    @extend_schema(
        summary="Get the authenticated athlete's basic profile",
        responses={200: AthleteProfileSerializer, 401: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        profile = AthleteProfile.objects.filter(user=request.user).first()
        return Response(AthleteProfileSerializer(profile or AthleteProfile()).data)

    @extend_schema(
        summary="Create or update the authenticated athlete's basic profile",
        description="Send canonical units. Omitted fields retain their values. "
        "Send null to mark a field as unknown.",
        parameters=[CSRF_HEADER],
        request=AthleteProfileSerializer,
        responses={
            200: AthleteProfileSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def patch(self, request):
        serializer = AthleteProfileSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        profile, _created = AthleteProfile.objects.update_or_create(
            user=request.user, defaults=serializer.validated_data
        )
        return Response(AthleteProfileSerializer(profile).data)


class AthletePreferencesView(APIView):
    def get_object(self):
        profile, _created = AthleteProfile.objects.get_or_create(user=self.request.user)
        return profile

    @extend_schema(
        summary="Get the authenticated athlete's preferences",
        responses={200: AthletePreferencesSerializer, 401: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        serializer = AthletePreferencesSerializer(self.get_object())
        return Response(serializer.data)

    @extend_schema(
        summary="Update the authenticated athlete's preferences",
        parameters=[CSRF_HEADER],
        request=AthletePreferencesSerializer,
        responses={
            200: AthletePreferencesSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def patch(self, request):
        requested_language = request.data.get("language")
        if requested_language in AthleteProfile.Language.values:
            translation.activate(requested_language)

        serializer = AthletePreferencesSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        profile, _created = AthleteProfile.objects.update_or_create(
            user=request.user, defaults=serializer.validated_data
        )
        return Response(AthletePreferencesSerializer(profile).data)


class ExercisePreferenceListView(ListCreateAPIView):
    serializer_class = ExercisePreferenceSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return ExercisePreference.objects.none()
        return ExercisePreference.objects.filter(owner=self.request.user).select_related(
            "exercise"
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(
        summary="List the authenticated athlete's exercise preferences and exclusions",
        responses={200: ExercisePreferenceSerializer(many=True), 401: OpenApiTypes.OBJECT},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Mark an exercise or movement pattern as preferred or excluded",
        parameters=[CSRF_HEADER],
        request=ExercisePreferenceSerializer,
        responses={
            201: ExercisePreferenceSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ExercisePreferenceDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = ExercisePreferenceSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return ExercisePreference.objects.none()
        return ExercisePreference.objects.filter(owner=self.request.user).select_related(
            "exercise"
        )

    @extend_schema(
        summary="Get an exercise preference or exclusion",
        responses={
            200: ExercisePreferenceSerializer,
            401: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Change an exercise preference or exclusion",
        parameters=[CSRF_HEADER],
        request=ExercisePreferenceSerializer,
        responses={
            200: ExercisePreferenceSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(
        summary="Remove an exercise preference or exclusion",
        parameters=[CSRF_HEADER],
        responses={
            204: None,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class BodyMeasurementView(APIView):
    @extend_schema(
        summary="List the authenticated athlete's body measurements",
        description="Results are chronological. Date range bounds are inclusive.",
        parameters=[BodyMeasurementFiltersSerializer],
        responses={
            200: BodyMeasurementSerializer(many=True),
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request):
        filters = BodyMeasurementFiltersSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        measurements = BodyMeasurement.objects.filter(profile__user=request.user)
        if date_from := filters.validated_data.get("date_from"):
            measurements = measurements.filter(measured_on__gte=date_from)
        if date_to := filters.validated_data.get("date_to"):
            measurements = measurements.filter(measured_on__lte=date_to)
        return Response(BodyMeasurementSerializer(measurements, many=True).data)

    @extend_schema(
        summary="Record a body weight measurement",
        description="Send canonical units. Existing measurements are never overwritten.",
        parameters=[CSRF_HEADER],
        request=BodyMeasurementSerializer,
        responses={
            201: BodyMeasurementSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def post(self, request):
        serializer = BodyMeasurementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            profile, _created = AthleteProfile.objects.select_for_update().get_or_create(
                user=request.user
            )
            measurement = BodyMeasurement.objects.create(
                profile=profile, **serializer.validated_data
            )
            latest = profile.body_measurements.order_by("-measured_on", "-pk").first()
            assert latest is not None
            if profile.weight_kg != latest.weight_kg:
                profile.weight_kg = latest.weight_kg
                profile.save(update_fields=["weight_kg", "updated_at"])
        return Response(BodyMeasurementSerializer(measurement).data, status=201)


class CapabilityProfileView(APIView):
    @extend_schema(
        summary="Get the authenticated athlete's capability profile",
        description="One entry per catalog dimension, in catalog order. The profile "
        "has no overall fitness classification. A dimension without records appears "
        "explicitly with status unknown and a null current value. " + CURRENT_VALUE_RULE,
        responses={200: CapabilityStateSerializer(many=True), 401: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        states = capability_states(request.user)
        return Response(CapabilityStateSerializer(states, many=True).data)


class CapabilityMeasurementsView(APIView):
    @extend_schema(
        summary="List the authenticated athlete's capability measurements",
        description="Chronological history of the records kept for the athlete, "
        "including the ones that are no longer in force.",
        parameters=[CapabilityMeasurementFiltersSerializer],
        responses={
            200: CapabilityMeasurementSerializer(many=True),
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request):
        filters = CapabilityMeasurementFiltersSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        measurements = CapabilityMeasurement.objects.filter(user=request.user)
        if dimension := filters.validated_data.get("dimension"):
            measurements = measurements.filter(dimension=dimension)
        if date_from := filters.validated_data.get("date_from"):
            measurements = measurements.filter(date__gte=date_from)
        if date_to := filters.validated_data.get("date_to"):
            measurements = measurements.filter(date__lte=date_to)
        serializer = CapabilityMeasurementSerializer(
            measurements.order_by("date", "id"), many=True
        )
        return Response(serializer.data)

    @extend_schema(
        summary="Record a capability measurement for the authenticated athlete",
        description="Each record adds to the history of its dimension. "
        + CURRENT_VALUE_RULE,
        parameters=[CSRF_HEADER],
        request=CapabilityMeasurementSerializer,
        responses={
            201: CapabilityMeasurementSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def post(self, request):
        serializer = CapabilityMeasurementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        measurement = CapabilityMeasurement.objects.create(
            user=request.user, **serializer.validated_data
        )
        return Response(CapabilityMeasurementSerializer(measurement).data, status=201)
