from django.db.models.deletion import RestrictedError
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.permissions import SAFE_METHODS
from rest_framework.viewsets import ModelViewSet

from apps.identity.views import ErrorDetailSerializer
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


class EquipmentTypeInUse(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "This equipment type is in use. Delete its equipment first."
    default_code = "equipment_type_in_use"


class EquipmentTypeViewSet(ModelViewSet[EquipmentType]):
    """Expose the catalog and let athletes manage the types that only they can see."""

    queryset = EquipmentType.objects.all()
    serializer_class = EquipmentTypeSerializer

    def get_queryset(self):
        visible = EquipmentType.objects.visible_to(self.request.user).select_related("current_schema")
        if self.request.method in SAFE_METHODS:
            return visible
        # The common types are read-only.
        return visible.filter(owner__isnull=False)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except RestrictedError as exc:
            raise EquipmentTypeInUse from exc

    @extend_schema(responses={204: None, 409: ErrorDetailSerializer})
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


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
