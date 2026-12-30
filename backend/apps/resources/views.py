from django.db import transaction
from django.db.models.deletion import RestrictedError
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.identity.views import ErrorDetailSerializer
from apps.identity.viewsets import OwnedModelViewSet

from .models import (
    AvailabilityException,
    AvailabilityWindow,
    EquipmentItem,
    EquipmentType,
    Location,
    ResourceAvailability,
)
from .serializers import (
    AvailabilityConflictSerializer,
    AvailabilityExceptionSerializer,
    AvailabilityFiltersSerializer,
    AvailabilityWindowSerializer,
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


class ResourceAvailabilityViewSet[Entry: ResourceAvailability](OwnedModelViewSet[Entry]):
    """Base for the entries that belong to either a location or a piece of equipment."""

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if self.action != "list":
            return queryset
        filters = AvailabilityFiltersSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        return queryset.filter(**filters.validated_data)

    @extend_schema(parameters=[AvailabilityFiltersSerializer])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class AvailabilityConflict(Exception):
    def __init__(self, windows):
        super().__init__()
        self.windows = windows


@extend_schema_view(
    create=extend_schema(responses={201: AvailabilityWindowSerializer, 409: AvailabilityConflictSerializer}),
    update=extend_schema(responses={200: AvailabilityWindowSerializer, 409: AvailabilityConflictSerializer}),
    partial_update=extend_schema(responses={200: AvailabilityWindowSerializer, 409: AvailabilityConflictSerializer}),
)
class AvailabilityWindowViewSet(ResourceAvailabilityViewSet[AvailabilityWindow]):
    """Manage the weekly hours in which a location or a piece of equipment is available."""

    queryset = AvailabilityWindow.objects.all()
    serializer_class = AvailabilityWindowSerializer

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except AvailabilityConflict as conflict:
            return self.conflict_response(conflict)

    def update(self, request, *args, **kwargs):
        try:
            return super().update(request, *args, **kwargs)
        except AvailabilityConflict as conflict:
            return self.conflict_response(conflict)

    def perform_create(self, serializer):
        self.save_without_conflicts(serializer, AvailabilityWindow())

    def perform_update(self, serializer):
        self.save_without_conflicts(serializer, serializer.instance)

    @transaction.atomic
    def save_without_conflicts(self, serializer, window):
        for field, value in serializer.validated_data.items():
            setattr(window, field, value)
        # Locking the resource keeps concurrent requests from storing windows that overlap.
        resource = window.location or window.equipment_item
        type(resource).objects.select_for_update().get(pk=resource.pk)
        if conflicts := window.conflicts():
            raise AvailabilityConflict(conflicts)
        serializer.save(owner=self.request.user)

    def conflict_response(self, conflict):
        return Response(
            {
                "detail": "The window overlaps others of the same resource.",
                "code": "availability_window_overlap",
                "conflicts": self.get_serializer(conflict.windows, many=True).data,
            },
            status=409,
        )


class AvailabilityExceptionViewSet(ResourceAvailabilityViewSet[AvailabilityException]):
    """Manage the days in which a location or a piece of equipment is unavailable."""

    queryset = AvailabilityException.objects.all()
    serializer_class = AvailabilityExceptionSerializer
