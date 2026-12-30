from django.db import transaction
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.exercises.models import Exercise, ExerciseParameter
from apps.exercises.parameters import canonical_parameters, validate_parameters

from .models import PerformedSet, TrainingSession


MAX_SETS = 500
# Largest integer that JavaScript clients, and the generated schema, represent exactly.
MAX_ID = 2**53 - 1
SETS_CODE = ExerciseParameter.Code.SETS.value


@extend_schema_field(
    {
        "type": "object",
        "additionalProperties": {
            "oneOf": [
                {"type": "number"},
                {"type": "string"},
                {
                    "type": "object",
                    "properties": {
                        "value": {"oneOf": [{"type": "number"}, {"type": "string"}]},
                        "unit": {"type": "string"},
                    },
                    "required": ["value", "unit"],
                },
            ]
        },
        "example": {"reps": 5, "load": {"value": 45, "unit": "lb"}, "rpe": 8.5},
    }
)
class MetricsField(serializers.DictField):
    pass


class PerformedSetSerializer(serializers.ModelSerializer):
    exercise = serializers.IntegerField(
        source="exercise_id",
        min_value=1,
        max_value=MAX_ID,
        help_text="Identifier of an exercise of the catalog.",
    )
    metrics = MetricsField(
        help_text="Results by parameter code of the exercise, except `sets`: each entry is "
        "one set. A quantity may be sent as {value, unit}. Returned in canonical units, "
        "with decimals as strings.",
    )

    class Meta:
        model = PerformedSet
        fields = ["id", "position", "exercise", "metrics"]
        read_only_fields = ["id", "position"]
        extra_kwargs = {
            "position": {"help_text": "Order within the session, starting at 1."}
        }


def _set_errors(
    exercise: Exercise | None, metrics: dict[str, object]
) -> dict[str, object]:
    if exercise is None:
        return {"exercise": [_("This exercise does not exist.")]}
    errors: dict[str, object] = dict(validate_parameters(exercise, metrics))
    if metrics.get(SETS_CODE) is not None:
        errors[SETS_CODE] = [_("Log each set as its own entry.")]
    for parameter in exercise.parameters.all():
        if (
            parameter.required
            and parameter.code != SETS_CODE
            and metrics.get(parameter.code) is None
        ):
            errors[parameter.code] = [_("This exercise requires this parameter.")]
    return {"metrics": errors} if errors else {}


class TrainingSessionSerializer(serializers.ModelSerializer):
    planned_session = serializers.IntegerField(
        source="planned_session_id",
        required=False,
        allow_null=True,
        min_value=1,
        max_value=MAX_ID,
        help_text="Planned session this one carries out, or null when it was ad hoc.",
    )
    sets = PerformedSetSerializer(  # type: ignore[call-arg]
        many=True,
        max_length=MAX_SETS,
        help_text="Sets in the order they were performed. Sending them replaces all the "
        "sets of the session.",
    )

    class Meta:
        model = TrainingSession
        fields = [
            "id",
            "owner",
            "planned_session",
            "date",
            "duration_s",
            "rpe",
            "pain_notes",
            "provenance",
            "sets",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "provenance", "created_at", "updated_at"]
        extra_kwargs = {
            "date": {
                "help_text": "Civil date of the session. It cannot be in the future."
            },
            "duration_s": {"help_text": "Session duration in seconds."},
            "rpe": {
                "help_text": "Session rating of perceived exertion, from 1 to 10."
            },
            "pain_notes": {
                "help_text": "Pain or discomfort noticed during the session."
            },
            "provenance": {
                "help_text": "Origin of the values reported in the session and its sets."
            },
        }

    def validate_sets(self, sets):
        exercises = Exercise.objects.prefetch_related("parameters").in_bulk(
            {item["exercise_id"] for item in sets}
        )
        errors = [
            _set_errors(exercises.get(item["exercise_id"]), item["metrics"])
            for item in sets
        ]
        if any(errors):
            raise serializers.ValidationError(errors)  # type: ignore[arg-type]
        return [
            {
                "exercise_id": item["exercise_id"],
                "metrics": canonical_parameters(
                    exercises[item["exercise_id"]], item["metrics"]
                ),
            }
            for item in sets
        ]

    @transaction.atomic
    def create(self, validated_data):
        sets = validated_data.pop("sets")
        session = super().create(validated_data)
        self._save_sets(session, sets)
        return session

    @transaction.atomic
    def update(self, instance, validated_data):
        sets = validated_data.pop("sets", None)
        # Saving first locks the row, so concurrent replacements of the sets take turns.
        session = super().update(instance, validated_data)
        if sets is not None:
            session.sets.all().delete()
            self._save_sets(session, sets)
        return session

    def _save_sets(self, session, sets):
        PerformedSet.objects.bulk_create(
            PerformedSet(session=session, position=position, **item)
            for position, item in enumerate(sets, start=1)
        )
