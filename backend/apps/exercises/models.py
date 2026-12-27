from dataclasses import dataclass
from decimal import Decimal

from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError
from django.db import models

from shared_kernel.measurements import Unit


class Exercise(models.Model):
    class Capacity(models.TextChoices):
        STRENGTH = "strength", "Strength"
        FINGER_STRENGTH = "finger_strength", "Finger strength"
        POWER = "power", "Power"
        ENDURANCE = "endurance", "Endurance"
        POWER_ENDURANCE = "power_endurance", "Power endurance"
        MOBILITY = "mobility", "Mobility"
        STABILITY = "stability", "Stability"
        TECHNIQUE = "technique", "Technique"

    class MovementPattern(models.TextChoices):
        PULL = "pull", "Pull"
        PUSH = "push", "Push"
        SQUAT = "squat", "Squat"
        HINGE = "hinge", "Hinge"
        LUNGE = "lunge", "Lunge"
        ROTATION = "rotation", "Rotation"
        ANTI_ROTATION = "anti_rotation", "Anti-rotation"
        CARRY = "carry", "Carry"
        LOCOMOTION = "locomotion", "Locomotion"
        HANG = "hang", "Hang"
        GRIP = "grip", "Grip"
        FOOTWORK = "footwork", "Footwork"

    class Experience(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class Intensity(models.TextChoices):
        LOW = "low", "Low"
        MODERATE = "moderate", "Moderate"
        HIGH = "high", "High"
        MAXIMAL = "maximal", "Maximal"

    name_es = models.CharField(max_length=160)
    name_en = models.CharField(max_length=160, blank=True)
    description_es = models.TextField()
    description_en = models.TextField(blank=True)
    cues_es = ArrayField(models.TextField(), default=list, blank=True)
    cues_en = ArrayField(models.TextField(), default=list, blank=True)
    objectives = ArrayField(models.TextField())
    primary_capacities = ArrayField(models.CharField(max_length=24, choices=Capacity))
    secondary_capacities = ArrayField(
        models.CharField(max_length=24, choices=Capacity), default=list, blank=True
    )
    movement_patterns = ArrayField(models.CharField(max_length=24, choices=MovementPattern))
    minimum_experience = models.CharField(max_length=16, choices=Experience)
    intensity = models.CharField(max_length=16, choices=Intensity)
    intensity_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(objectives__len__gt=0),
                name="exercise_has_objectives",
            ),
            models.CheckConstraint(
                condition=models.Q(primary_capacities__len__gt=0),
                name="exercise_has_primary_capacity",
            ),
            models.CheckConstraint(
                condition=models.Q(movement_patterns__len__gt=0),
                name="exercise_has_movement_pattern",
            ),
        ]


class ExercisePrecaution(models.Model):
    class BodyZone(models.TextChoices):
        NECK = "neck", "Neck"
        SHOULDER = "shoulder", "Shoulder"
        ELBOW = "elbow", "Elbow"
        WRIST = "wrist", "Wrist"
        HAND = "hand", "Hand"
        FINGERS = "fingers", "Fingers"
        BACK = "back", "Back"
        HIP = "hip", "Hip"
        KNEE = "knee", "Knee"
        ANKLE = "ankle", "Ankle"
        FOOT = "foot", "Foot"

    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="precautions")
    body_zone = models.CharField(max_length=16, choices=BodyZone)
    note = models.TextField()

    class Meta:
        ordering = ["id"]


class ParameterValueType(models.TextChoices):
    INTEGER = "integer", "Integer"
    DECIMAL = "decimal", "Decimal"
    CHOICE = "choice", "Choice"
    TEXT = "text", "Text"


@dataclass(frozen=True, slots=True)
class ParameterDefinition:
    """Type, canonical unit and widest range accepted for a parameter code."""

    value_type: str
    unit: str | None = None
    minimum: Decimal | None = None
    maximum: Decimal | None = None
    pattern: str | None = None
    example: str | None = None


TEMPO_PATTERN = r"(?:[0-9xX]-){1,3}[0-9xX]|[0-9xX]{2,4}"
PARAMETER_DEFINITIONS: dict[str, ParameterDefinition] = {
    "sets": ParameterDefinition(
        ParameterValueType.INTEGER, minimum=Decimal(1), maximum=Decimal(100)
    ),
    "reps": ParameterDefinition(
        ParameterValueType.INTEGER,
        unit=Unit.REPETITION,
        minimum=Decimal(0),
        maximum=Decimal(1000),
    ),
    "load": ParameterDefinition(
        ParameterValueType.DECIMAL,
        unit=Unit.KILOGRAM,
        minimum=Decimal(0),
        maximum=Decimal(2000),
    ),
    "assistance": ParameterDefinition(
        ParameterValueType.DECIMAL,
        unit=Unit.KILOGRAM,
        minimum=Decimal(0),
        maximum=Decimal(500),
    ),
    "duration": ParameterDefinition(
        ParameterValueType.DECIMAL,
        unit=Unit.SECOND,
        minimum=Decimal(1),
        maximum=Decimal(86400),
    ),
    "rest": ParameterDefinition(
        ParameterValueType.DECIMAL,
        unit=Unit.SECOND,
        minimum=Decimal(0),
        maximum=Decimal(3600),
    ),
    "rpe": ParameterDefinition(
        ParameterValueType.DECIMAL, minimum=Decimal(1), maximum=Decimal(10)
    ),
    "rir": ParameterDefinition(
        ParameterValueType.DECIMAL, minimum=Decimal(0), maximum=Decimal(10)
    ),
    "tempo": ParameterDefinition(
        ParameterValueType.TEXT, pattern=TEMPO_PATTERN, example="3-1-1-0"
    ),
    "grip": ParameterDefinition(ParameterValueType.CHOICE),
    "edge": ParameterDefinition(
        ParameterValueType.DECIMAL,
        unit=Unit.MILLIMETER,
        minimum=Decimal(0),
        maximum=Decimal(200),
    ),
}
_MEASURED_CODES = [
    code
    for code, definition in PARAMETER_DEFINITIONS.items()
    if definition.value_type != ParameterValueType.CHOICE
    and definition.value_type != ParameterValueType.TEXT
]
_UNMEASURED_CODES = [
    code for code in PARAMETER_DEFINITIONS if code not in _MEASURED_CODES
]
_CHOICE_CODES = [
    code
    for code, definition in PARAMETER_DEFINITIONS.items()
    if definition.value_type == ParameterValueType.CHOICE
]


class ExerciseParameter(models.Model):
    class Code(models.TextChoices):
        SETS = "sets", "Sets"
        REPS = "reps", "Repetitions"
        LOAD = "load", "Load"
        ASSISTANCE = "assistance", "Assistance"
        DURATION = "duration", "Duration"
        REST = "rest", "Rest"
        RPE = "rpe", "RPE"
        RIR = "rir", "RIR"
        TEMPO = "tempo", "Tempo"
        GRIP = "grip", "Grip"
        EDGE = "edge", "Edge"

    RANGE_MAX_DIGITS = 8
    RANGE_DECIMAL_PLACES = 3

    exercise = models.ForeignKey(
        Exercise, on_delete=models.CASCADE, related_name="parameters"
    )
    code = models.CharField(max_length=16, choices=Code)
    required = models.BooleanField(default=False)
    min_value = models.DecimalField(
        max_digits=RANGE_MAX_DIGITS,
        decimal_places=RANGE_DECIMAL_PLACES,
        null=True,
        blank=True,
    )
    max_value = models.DecimalField(
        max_digits=RANGE_MAX_DIGITS,
        decimal_places=RANGE_DECIMAL_PLACES,
        null=True,
        blank=True,
    )
    allowed_values = ArrayField(
        models.CharField(max_length=32), default=list, blank=True
    )

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["exercise", "code"], name="exercise_parameter_unique_code"
            ),
            models.CheckConstraint(
                condition=models.Q(min_value__lte=models.F("max_value"))
                | models.Q(min_value__isnull=True)
                | models.Q(max_value__isnull=True),
                name="exercise_parameter_ordered_range",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    code__in=_UNMEASURED_CODES,
                    min_value__isnull=True,
                    max_value__isnull=True,
                )
                | models.Q(code__in=_MEASURED_CODES),
                name="exercise_parameter_range_only_for_measures",
            ),
            models.CheckConstraint(
                condition=models.Q(code__in=_CHOICE_CODES, allowed_values__len__gt=0)
                | ~models.Q(code__in=_CHOICE_CODES),
                name="exercise_parameter_choice_requires_values",
            ),
            models.CheckConstraint(
                condition=models.Q(code__in=_CHOICE_CODES)
                | models.Q(allowed_values__len=0),
                name="exercise_parameter_values_only_for_choice",
            ),
        ]

    @property
    def definition(self) -> ParameterDefinition:
        return PARAMETER_DEFINITIONS[self.code]

    @property
    def value_type(self) -> str:
        return self.definition.value_type

    @property
    def unit(self) -> str | None:
        return self.definition.unit

    @property
    def pattern(self) -> str | None:
        return self.definition.pattern

    @property
    def minimum(self) -> Decimal | None:
        """Lowest accepted value: the exercise's bound when it is tighter."""
        if self.min_value is None or self.definition.minimum is None:
            return self.definition.minimum
        return max(self.min_value, self.definition.minimum)

    @property
    def maximum(self) -> Decimal | None:
        """Highest accepted value: the exercise's bound when it is tighter."""
        if self.max_value is None or self.definition.maximum is None:
            return self.definition.maximum
        return min(self.max_value, self.definition.maximum)

    @property
    def choices(self) -> list[str]:
        if self.definition.value_type != ParameterValueType.CHOICE:
            return []
        return list(self.allowed_values)

    def clean(self):
        super().clean()
        definition = self.definition
        errors = {}
        if definition.value_type == ParameterValueType.CHOICE:
            values = set(self.allowed_values)
            if (
                not values
                or len(values) != len(self.allowed_values)
                or not all(value.strip() for value in values)
            ):
                errors["allowed_values"] = "Enter unique, non-empty allowed values."
        elif self.allowed_values:
            errors["allowed_values"] = "Only choice parameters take allowed values."
        for field, bound in (("min_value", self.min_value), ("max_value", self.max_value)):
            if bound is None:
                continue
            if definition.minimum is None or definition.maximum is None:
                errors[field] = "This parameter takes no range."
            elif not definition.minimum <= bound <= definition.maximum:
                errors[field] = (
                    f"Must be between {definition.minimum.normalize():f} "
                    f"and {definition.maximum.normalize():f}."
                )
        if (
            self.min_value is not None
            and self.max_value is not None
            and self.min_value > self.max_value
        ):
            errors["max_value"] = "Must be greater than or equal to min_value."
        if errors:
            raise ValidationError(errors)
