from django.contrib.auth import get_user_model
from django.db import transaction

from apps.identity.viewsets import OwnedModelViewSet

from .models import (
    OccasionalActivity,
    RecurringActivity,
    ScheduleConstraint,
    TemporaryModification,
)
from .serializers import (
    OccasionalActivitySerializer,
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
