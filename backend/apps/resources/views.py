from apps.identity.viewsets import OwnedModelViewSet

from .models import Location
from .serializers import LocationSerializer


class LocationViewSet(OwnedModelViewSet[Location]):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
