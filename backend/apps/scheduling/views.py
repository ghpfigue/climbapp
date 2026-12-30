from django.contrib.auth import get_user_model
from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.viewsets import OwnedModelViewSet

from .free_time import free_time
from .models import (
    OccasionalActivity,
    RecurringActivity,
    ScheduleConstraint,
    TemporaryModification,
)
from .occurrences import expand_schedule
from .serializers import (
    FreeTimeFiltersSerializer,
    FreeTimeSerializer,
    OccasionalActivitySerializer,
    OccurrenceFiltersSerializer,
    OccurrenceSerializer,
    RecurringActivitySerializer,
    ScheduleConstraintSerializer,
    TemporaryModificationSerializer,
)


class RecurringActivityViewSet(OwnedModelViewSet[RecurringActivity]):
    queryset = RecurringActivity.objects.all()
    serializer_class = RecurringActivitySerializer


class OccasionalActivityViewSet(OwnedModelViewSet[OccasionalActivity]):
    queryset = OccasionalActivity.objects.all()
    serializer_class = OccasionalActivitySerializer


class TemporaryModificationViewSet(OwnedModelViewSet[TemporaryModification]):
    queryset = TemporaryModification.objects.all()
    serializer_class = TemporaryModificationSerializer


class ScheduleConstraintViewSet(OwnedModelViewSet[ScheduleConstraint]):
    queryset = ScheduleConstraint.objects.all()
    serializer_class = ScheduleConstraintSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self.lock_athlete(request)
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.lock_athlete(request)
        return super().update(request, *args, **kwargs)

    def lock_athlete(self, request):
        """Serialize writes, so concurrent requests cannot both pass validation."""
        get_user_model().objects.select_for_update().get(pk=request.user.pk)


class OccurrencesView(APIView):
    """The schedule of a range of dates, with temporary modifications applied."""

    @extend_schema(
        operation_id="schedule_occurrences_list",
        parameters=[OccurrenceFiltersSerializer],
        responses=OccurrenceSerializer(many=True),
    )
    def get(self, request):
        filters = OccurrenceFiltersSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        occurrences = expand_schedule(
            request.user,
            filters.validated_data["starts_on"],
            filters.validated_data["ends_on"],
        )
        return Response(OccurrenceSerializer(occurrences, many=True).data)


class FreeTimeView(APIView):
    """When the athlete can still train on a date."""

    @extend_schema(parameters=[FreeTimeFiltersSerializer], responses=FreeTimeSerializer)
    def get(self, request):
        filters = FreeTimeFiltersSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        return Response(
            FreeTimeSerializer(
                free_time(request.user, filters.validated_data["date"])
            ).data
        )
