from django.utils.translation import get_language
from rest_framework import serializers

from .models import Exercise, ExercisePrecaution


class ExerciseFiltersSerializer(serializers.Serializer):
    capacity = serializers.ChoiceField(
        choices=Exercise.Capacity.choices,
        required=False,
        help_text="Match a primary or secondary capacity.",
    )
    pattern = serializers.ChoiceField(
        choices=Exercise.MovementPattern.choices,
        required=False,
        help_text="Match a movement pattern.",
    )
    language = serializers.ChoiceField(
        choices=["es", "en"],
        required=False,
        help_text="Override the profile language. Missing English content falls back to Spanish.",
    )


class ExercisePrecautionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExercisePrecaution
        fields = ("body_zone", "note")
        read_only_fields = fields


class ExerciseSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    cues = serializers.SerializerMethodField()
    precautions = ExercisePrecautionSerializer(many=True, read_only=True)
    is_excluded = serializers.SerializerMethodField()

    class Meta:
        model = Exercise
        fields = (
            "id",
            "name",
            "description",
            "cues",
            "objectives",
            "primary_capacities",
            "secondary_capacities",
            "movement_patterns",
            "minimum_experience",
            "intensity",
            "intensity_notes",
            "precautions",
            "is_excluded",
        )
        read_only_fields = fields

    def get_name(self, exercise: Exercise) -> str:
        return self.localized(exercise.name_es, exercise.name_en)

    def get_description(self, exercise: Exercise) -> str:
        return self.localized(exercise.description_es, exercise.description_en)

    def get_cues(self, exercise: Exercise) -> list[str]:
        return self.localized(exercise.cues_es, exercise.cues_en)

    def get_is_excluded(self, exercise: Exercise) -> bool:
        if exercise.pk in self.context.get("excluded_exercise_ids", set()):
            return True
        excluded_patterns = self.context.get("excluded_movement_patterns", set())
        return any(pattern in excluded_patterns for pattern in exercise.movement_patterns)

    def localized[T](self, spanish: T, english: T) -> T:
        if self.context.get("language", get_language()) == "en" and english:
            return english
        return spanish
