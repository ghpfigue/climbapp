from collections import defaultdict

from django.db import transaction
from django.utils.translation import get_language
from rest_framework import serializers

from .catalog import add_schema_version, create_custom_type
from .models import EquipmentItem, EquipmentType, Location
from .schemas import EquipmentSchemaError, clean_custom_schema, clean_equipment_properties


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


class AthleteLocationField(serializers.PrimaryKeyRelatedField):
    """Accept the authenticated athlete's locations that are still in use."""

    def get_queryset(self):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return Location.objects.none()
        return Location.objects.filter(owner=request.user, is_archived=False)


class VisibleEquipmentTypeField(serializers.PrimaryKeyRelatedField):
    """Accept the catalog types and the authenticated athlete's own ones."""

    def get_queryset(self):
        request = self.context.get("request")
        if request is None:
            return EquipmentType.objects.none()
        return EquipmentType.objects.visible_to(request.user).select_related("current_schema")


class EquipmentTypeSerializer(serializers.ModelSerializer):
    schema_version = serializers.IntegerField(
        source="current_schema.number",
        read_only=True,
        allow_null=True,
        help_text="Version of the properties schema that new equipment of this type validates against.",
    )
    properties_schema = serializers.JSONField(
        source="current_schema.schema",
        required=False,
        allow_null=True,
        help_text=(
            "JSON Schema of the properties that the type admits. Numeric properties carry their canonical unit in "
            "x-unit. Custom types accept string, number, integer, boolean and array properties without references or "
            "patterns, and default to no properties. Changing it publishes a new version."
        ),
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
        read_only_fields = ["id", "owner", "slug", "created_at", "updated_at"]

    def validate_properties_schema(self, schema):
        try:
            return clean_custom_schema(schema)
        except EquipmentSchemaError as exc:
            raise serializers.ValidationError(str(exc)) from exc

    def create(self, validated_data):
        schema = validated_data.pop("current_schema", {}).get("schema")
        return create_custom_type(schema=clean_custom_schema({}) if schema is None else schema, **validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        schema = validated_data.pop("current_schema", {}).get("schema")
        equipment_type = super().update(instance, validated_data)
        if schema is not None and schema != equipment_type.current_schema.schema:
            add_schema_version(equipment_type, schema)
        return equipment_type

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if self.context.get("language", get_language()) == "en":
            data["name"] = instance.name_en or data["name"]
            data["description"] = instance.description_en or data["description"]
        return data


class EquipmentItemFiltersSerializer(serializers.Serializer):
    location = serializers.IntegerField(
        required=False, min_value=1, help_text="Include only the equipment at this location."
    )


class EquipmentItemSerializer(serializers.ModelSerializer):
    location = AthleteLocationField(queryset=Location.objects.none())
    equipment_type = VisibleEquipmentTypeField(queryset=EquipmentType.objects.none())
    properties = serializers.DictField(
        required=False,
        help_text=(
            "Properties that the equipment type admits. Quantities are returned as numbers in the canonical unit "
            'declared by properties_schema. They are accepted in that form or as {"value": 10, "unit": "mm"}.'
        ),
    )
    schema_version = serializers.IntegerField(
        source="schema_version.number",
        read_only=True,
        help_text="Version of the type's properties schema that the properties were validated against.",
    )
    properties_schema = serializers.JSONField(
        source="schema_version.schema",
        read_only=True,
        help_text="JSON Schema of that version, with the canonical unit of each numeric property.",
    )

    class Meta:
        model = EquipmentItem
        fields = [
            "id",
            "owner",
            "location",
            "equipment_type",
            "name",
            "properties",
            "schema_version",
            "properties_schema",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {"name": {"help_text": "Optional label to tell similar pieces apart."}}

    def validate(self, attrs):
        item = self.instance
        equipment_type = attrs["equipment_type"] if item is None else attrs.get("equipment_type", item.equipment_type)
        type_changed = item is None or equipment_type != item.equipment_type
        # Edits that leave the properties alone keep the version that validated them.
        if not type_changed and "properties" not in attrs:
            return attrs

        schema_version = equipment_type.current_schema
        if schema_version is None:
            raise serializers.ValidationError({"equipment_type": ["This type does not define its properties yet."]})
        properties = attrs.get("properties", item.properties if item else {})
        normalized, errors = clean_equipment_properties(schema_version.schema, properties)
        if errors:
            messages = defaultdict(list)
            for error in errors:
                messages[error.field or "non_field_errors"].append(error.message)
            raise serializers.ValidationError({"properties": messages})
        return {**attrs, "properties": normalized, "schema_version": schema_version}
