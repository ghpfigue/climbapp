from rest_framework import serializers

from .models import AthleteGoal, AthleteProfile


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


class AthleteGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteGoal
        fields = [
            "id",
            "type",
            "description",
            "target_metric",
            "priority",
            "target_date",
            "status",
            "status_changed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["status", "status_changed_at", "created_at", "updated_at"]
        extra_kwargs = {
            "type": {
                "allow_blank": False,
                "help_text": "Category chosen by the athlete.",
            },
            "description": {"allow_blank": False},
            "target_metric": {
                "help_text": "Optional observable success metric represented as JSON.",
            },
            "target_date": {"help_text": "Optional target date in YYYY-MM-DD format."},
        }


class AthleteGoalUpdateSerializer(AthleteGoalSerializer):
    status = serializers.ChoiceField(
        choices=AthleteGoal.Status.choices,
        required=False,
    )


class AthleteGoalFiltersSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=AthleteGoal.Status.choices,
        required=False,
    )


class AthleteGoalConflictSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField()
    limit = serializers.IntegerField(min_value=1)
