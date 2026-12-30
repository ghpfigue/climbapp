from drf_spectacular.utils import extend_schema
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.identity.viewsets import OwnedModelViewSet

from .models import EquipmentItem, EquipmentType, Location
from .serializers import (
    EquipmentItemFiltersSerializer,
    EquipmentItemSerializer,
    EquipmentTypeSerializer,
    LocationSerializer,
)


class LocationViewSet(OwnedModelViewSet[Location]):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


class EquipmentTypeViewSet(ReadOnlyModelViewSet[EquipmentType]):
    """Expose the catalog types and the authenticated athlete's own types."""

    queryset = EquipmentType.objects.all()
    serializer_class = EquipmentTypeSerializer

    def get_queryset(self):
        return EquipmentType.objects.visible_to(self.request.user).select_related("current_schema")


class EquipmentItemViewSet(OwnedModelViewSet[EquipmentItem]):
    """Manage the equipment that the authenticated athlete has at each location."""

    queryset = EquipmentItem.objects.select_related("equipment_type", "schema_version")
    serializer_class = EquipmentItemSerializer

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if self.action != "list":
            return queryset
        filters = EquipmentItemFiltersSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        if location := filters.validated_data.get("location"):
            queryset = queryset.filter(location=location)
        return queryset

    @extend_schema(parameters=[EquipmentItemFiltersSerializer])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
