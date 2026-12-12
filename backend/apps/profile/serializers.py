from rest_framework import serializers

from .models import AthleteProfile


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
