from django.utils import timezone
from rest_framework import serializers

from .models import AthleteProfile, Injury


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


class InjuryFiltersSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Injury.Status.choices, required=False)


class InjurySerializer(serializers.ModelSerializer):
    class Meta:
        model = Injury
        fields = [
            "id",
            "description",
            "body_zone",
            "severity",
            "status",
            "restricted_movement_patterns",
            "created_at",
            "updated_at",
            "status_changed_at",
            "resolved_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "status_changed_at",
            "resolved_at",
        ]

    def create(self, validated_data):
        now = timezone.now()
        validated_data["status_changed_at"] = now
        if validated_data.get("status", Injury.Status.ACTIVE) == Injury.Status.RESOLVED:
            validated_data["resolved_at"] = now
        return super().create(validated_data)

    def update(self, instance, validated_data):
        new_status = validated_data.get("status")
        if new_status is not None and new_status != instance.status:
            now = timezone.now()
            validated_data["status_changed_at"] = now
            validated_data["resolved_at"] = (
                now if new_status == Injury.Status.RESOLVED else None
            )
        return super().update(instance, validated_data)
