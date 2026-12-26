from django.utils import translation
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AthleteProfile
from .serializers import AthletePreferencesSerializer, AthleteProfileSerializer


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
