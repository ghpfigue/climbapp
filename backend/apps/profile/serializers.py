from rest_framework import serializers

from .models import AthleteProfile, BodyMeasurement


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


class BodyMeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyMeasurement
        fields = ["id", "measured_on", "weight_kg", "provenance", "created_at"]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "measured_on": {"help_text": "Civil date on which the weight was measured."},
            "weight_kg": {"help_text": "Body mass in kilograms."},
            "provenance": {"help_text": "How the body weight measurement was obtained."},
        }


class BodyMeasurementFiltersSerializer(serializers.Serializer):
    date_from = serializers.DateField(
        required=False, help_text="Include measurements on or after this date."
    )
    date_to = serializers.DateField(
        required=False, help_text="Include measurements on or before this date."
    )

    def validate(self, attrs):
        if (
            attrs.get("date_from")
            and attrs.get("date_to")
            and attrs["date_from"] > attrs["date_to"]
        ):
            raise serializers.ValidationError(
                {"date_to": "Must be on or after date_from."}
            )
        return attrs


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
