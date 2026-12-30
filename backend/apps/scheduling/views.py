from apps.identity.viewsets import OwnedModelViewSet

from .models import OccasionalActivity, RecurringActivity, TemporaryModification
from .serializers import (
    OccasionalActivitySerializer,
    RecurringActivitySerializer,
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
