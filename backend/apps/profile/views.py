from functools import cached_property

from django.db import transaction
from django.db.models import QuerySet
from django.utils import translation
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.consents.models import ConsentType
from apps.consents.services import has_consent

from .models import AthleteProfile, BodyMeasurement, ExercisePreference, Injury
from .serializers import (
    AthletePreferencesSerializer,
    AthleteProfileSerializer,
    BodyMeasurementFiltersSerializer,
    BodyMeasurementSerializer,
    ExercisePreferenceSerializer,
    InjuryFiltersSerializer,
    InjurySerializer,
)

CSRF_HEADER = OpenApiParameter(
    "X-CSRFToken",
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="Token from GET /api/auth/csrf or the latest successful login.",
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


class HasHealthDataConsent(BasePermission):
    message = {
        "detail": "Grant health data consent before managing injuries.",
        "code": "health_data_consent_required",
        "consent_type": ConsentType.HEALTH_DATA,
    }

    def has_permission(self, request, view):
        return has_consent(request.user, ConsentType.HEALTH_DATA)


class InjuryListView(ListCreateAPIView[Injury]):
    permission_classes = [IsAuthenticated, HasHealthDataConsent]
    serializer_class = InjurySerializer

    @cached_property
    def filters(self):
        serializer = InjuryFiltersSerializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def get_queryset(self) -> QuerySet[Injury]:
        queryset = Injury.objects.filter(owner_id=self.request.user.pk)
        if status := self.filters.get("status"):
            queryset = queryset.filter(status=status)
        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(
        summary="List the authenticated athlete's injury history",
        parameters=[InjuryFiltersSerializer],
        responses={
            200: InjurySerializer(many=True),
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Record an injury and its movement restrictions",
        parameters=[CSRF_HEADER],
        request=InjurySerializer,
        responses={
            201: InjurySerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class InjuryDetailView(RetrieveUpdateAPIView[Injury]):
    permission_classes = [IsAuthenticated, HasHealthDataConsent]
    serializer_class = InjurySerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self) -> QuerySet[Injury]:
        return Injury.objects.filter(owner_id=self.request.user.pk)

    @extend_schema(
        summary="Get an injury from the authenticated athlete's history",
        responses={
            200: InjurySerializer,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Update an injury or change its status",
        parameters=[CSRF_HEADER],
        request=InjurySerializer,
        responses={
            200: InjurySerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)
