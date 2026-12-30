from apps.identity.viewsets import OwnedModelViewSet

from .models import TrainingSession
from .serializers import TrainingSessionSerializer


class TrainingSessionViewSet(OwnedModelViewSet[TrainingSession]):
    queryset = TrainingSession.objects.prefetch_related("sets")
    serializer_class = TrainingSessionSerializer
