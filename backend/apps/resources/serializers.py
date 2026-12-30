from django.utils.translation import get_language
from rest_framework import serializers

from .models import EquipmentType, Location


class AthleteLocationField(serializers.PrimaryKeyRelatedField):
    """Accept only the authenticated athlete's locations that are not archived."""

    def get_queryset(self):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return Location.objects.none()
        return Location.objects.filter(owner=request.user, is_archived=False)


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = [
            "id",
            "owner",
            "name",
            "type",
            "is_archived",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "is_archived", "created_at", "updated_at"]


class EquipmentTypeSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    schema_version = serializers.IntegerField(
        source="current_schema.number",
        read_only=True,
        allow_null=True,
        help_text="Version of the properties schema that new equipment of this type validates against.",
    )
    properties_schema = serializers.JSONField(
        source="current_schema.schema",
        read_only=True,
        allow_null=True,
        help_text="JSON Schema of the properties that the type admits. Numeric properties carry their canonical unit.",
    )

    class Meta:
        model = EquipmentType
        fields = [
            "id",
            "owner",
            "slug",
            "name",
            "description",
            "schema_version",
            "properties_schema",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_name(self, equipment_type: EquipmentType) -> str:
        return self.localized(equipment_type.name, equipment_type.name_en)

    def get_description(self, equipment_type: EquipmentType) -> str:
        return self.localized(equipment_type.description, equipment_type.description_en)

    def localized[T](self, spanish: T, english: T) -> T:
        if self.context.get("language", get_language()) == "en" and english:
            return english
        return spanish
