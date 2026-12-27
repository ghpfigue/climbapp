from django.db.models import Q
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.identity.viewsets import OwnedModelViewSet

from .models import EquipmentType, Location
from .serializers import EquipmentTypeSerializer, LocationSerializer


class LocationViewSet(OwnedModelViewSet[Location]):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


class EquipmentTypeViewSet(ReadOnlyModelViewSet[EquipmentType]):
    """Expose the catalog types and the authenticated athlete's own types."""

    queryset = EquipmentType.objects.select_related("current_schema")
    serializer_class = EquipmentTypeSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        return queryset.filter(Q(owner__isnull=True) | Q(owner=user))
