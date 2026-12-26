from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import MaxValueValidator
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from shared_kernel.measurements import FractionalCountError, Quantity

from .capabilities import Status
from .models import AthleteProfile, CapabilityMeasurement


class AthleteProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteProfile
        fields = [
            "display_name",
            "birth_date",
            "height_m",
            "weight_kg",
            "training_years",
            "weekly_training_sessions",
            "weekly_training_duration_s",
            "weekly_training_intensity",
        ]
        extra_kwargs = {
            "display_name": {"allow_blank": False},
            "height_m": {"help_text": "Height in meters."},
            "weight_kg": {"help_text": "Body mass in kilograms."},
            "training_years": {"help_text": "Years of sports training experience."},
            "weekly_training_sessions": {"help_text": "Training sessions per week."},
            "weekly_training_duration_s": {
                "help_text": "Total weekly training duration in seconds.",
            },
            "weekly_training_intensity": {
                "allow_blank": False,
                "help_text": "Typical self-reported training intensity for the week.",
            },
        }


class AthletePreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteProfile
        fields = [
            "language",
            "time_zone",
            "unit_system",
            "boulder_grade_system",
            "sport_grade_system",
        ]


class CapabilityMeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CapabilityMeasurement
        fields = [
            "id",
            "dimension",
            "metric",
            "value",
            "unit",
            "provenance",
            "date",
            "confidence",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "dimension": {"help_text": "Capability dimension from the catalog."},
            "metric": {
                "help_text": "Code of the metric or scale observed, e.g. max_hang_time."
            },
            "value": {
                "help_text": "Observed amount in the given unit. Returned in the canonical "
                "unit, as a decimal string."
            },
            "unit": {
                "help_text": "Unit of the sent value. Pounds and minutes are converted to "
                "kilograms and seconds for storage."
            },
            "date": {
                "help_text": "Civil date of the observation. It cannot be in the future."
            },
            "provenance": {
                "help_text": "Origin of the value: measured, self_reported, estimated, "
                "imported, calculated, ai_inferred or unknown."
            },
            "confidence": {
                "help_text": "How trustworthy the value is: high, medium or low."
            },
        }

    def validate(self, attrs):
        try:
            quantity = Quantity.from_value(
                attrs["value"],
                attrs["unit"],
                decimal_places=CapabilityMeasurement.VALUE_DECIMAL_PLACES,
            )
        except FractionalCountError:
            raise serializers.ValidationError(
                {"value": _("Enter a whole number of repetitions.")}
            ) from None
        try:
            MaxValueValidator(CapabilityMeasurement.storage_limit())(quantity.value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"value": exc.messages}) from None
        return attrs | {"value": quantity.value, "unit": quantity.unit.value}


class CapabilityStateSerializer(serializers.Serializer):
    dimension = serializers.ChoiceField(choices=CapabilityMeasurement.Dimension.choices)
    status = serializers.ChoiceField(
        choices=Status.choices,
        help_text="unknown when the athlete has no record for the dimension.",
    )
    current = CapabilityMeasurementSerializer(
        allow_null=True, help_text="Record in force, or null when the status is unknown."
    )


class CapabilityMeasurementFiltersSerializer(serializers.Serializer):
    dimension = serializers.ChoiceField(
        choices=CapabilityMeasurement.Dimension.choices, required=False
    )
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
