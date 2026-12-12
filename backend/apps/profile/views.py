from django.utils import translation
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AthleteProfile
from .serializers import AthletePreferencesSerializer


CSRF_HEADER = OpenApiParameter(
    "X-CSRFToken",
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="Token from GET /api/auth/csrf or the latest successful login.",
)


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

        serializer = AthletePreferencesSerializer(
            self.get_object(), data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
