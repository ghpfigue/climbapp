from apps.identity.viewsets import OwnedModelViewSet

from .models import ClimbingSession
from .serializers import ClimbingSessionSerializer


class ClimbingSessionViewSet(OwnedModelViewSet[ClimbingSession]):
    queryset = ClimbingSession.objects.select_related("location")
    serializer_class = ClimbingSessionSerializer
