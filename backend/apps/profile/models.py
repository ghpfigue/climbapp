from decimal import Decimal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.exercises.models import Exercise
from shared_kernel.measurements import Provenance

METRIC_CODE_PATTERN = r"^[a-z][a-z0-9_]*$"
from shared_kernel.measurements import Provenance


def validate_iana_time_zone(value):
    try:
        ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError):
        raise ValidationError(
            _("Enter a valid IANA time zone."), code="invalid_time_zone"
        ) from None


class AthleteProfile(models.Model):
    class Language(models.TextChoices):
        SPANISH = "es", _("Spanish")
        ENGLISH = "en", _("English")

    class UnitSystem(models.TextChoices):
        METRIC = "metric", _("Metric")
        IMPERIAL = "imperial", _("Imperial")

    class BoulderGradeSystem(models.TextChoices):
        FONTAINEBLEAU = "fontainebleau", _("Fontainebleau")
        V_SCALE = "v_scale", _("V scale")

    class SportGradeSystem(models.TextChoices):
        FRENCH = "french", _("French")
        UIAA = "uiaa", "UIAA"
        YOSEMITE_DECIMAL = "yds", "YDS"

    class TrainingIntensity(models.TextChoices):
        LOW = "low", _("Low")
        MODERATE = "moderate", _("Moderate")
        HIGH = "high", _("High")

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="athlete_profile",
    )
    display_name = models.CharField(max_length=150, null=True, blank=True)
    birth_date = models.DateField(
        null=True, blank=True, validators=[MaxValueValidator(timezone.localdate)]
    )
    height_m = models.DecimalField(
        max_digits=4,
        decimal_places=3,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal("0.50")),
            MaxValueValidator(Decimal("3.00")),
        ],
    )
    weight_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("1")), MaxValueValidator(Decimal("700"))],
    )
    training_years = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("120"))],
    )
    weekly_training_sessions = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(168)]
    )
    weekly_training_duration_s = models.PositiveIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(7 * 24 * 60 * 60)]
    )
    weekly_training_intensity = models.CharField(
        max_length=8, choices=TrainingIntensity, null=True, blank=True
    )
    language = models.CharField(
        max_length=2,
        choices=Language,
        default=Language.SPANISH,
    )
    time_zone = models.CharField(
        max_length=64,
        default="America/Argentina/Cordoba",
        validators=[validate_iana_time_zone],
    )
    unit_system = models.CharField(
        max_length=8,
        choices=UnitSystem,
        default=UnitSystem.METRIC,
    )
    boulder_grade_system = models.CharField(
        max_length=16,
        choices=BoulderGradeSystem,
        default=BoulderGradeSystem.FONTAINEBLEAU,
    )
    sport_grade_system = models.CharField(
        max_length=8,
        choices=SportGradeSystem,
        default=SportGradeSystem.FRENCH,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ExercisePreference(models.Model):
    class PreferenceType(models.TextChoices):
        PREFERRED = "preferred", _("Preferred")
        EXCLUDED = "excluded", _("Excluded")

    class ConstraintType(models.TextChoices):
        SOFT = "soft", _("Soft")
        HARD = "hard", _("Hard")

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exercise_preferences",
    )
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.CASCADE,
        related_name="athlete_preferences",
        null=True,
        blank=True,
    )
    movement_pattern = models.CharField(
        max_length=24,
        choices=Exercise.MovementPattern,
        null=True,
        blank=True,
    )
    preference_type = models.CharField(max_length=9, choices=PreferenceType)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(exercise__isnull=False, movement_pattern__isnull=True)
                    | models.Q(exercise__isnull=True, movement_pattern__isnull=False)
                ),
                name="exercise_preference_one_target",
            ),
            models.UniqueConstraint(
                fields=["owner", "exercise"],
                condition=models.Q(exercise__isnull=False),
                name="exercise_preference_unique_owner_exercise",
            ),
            models.UniqueConstraint(
                fields=["owner", "movement_pattern"],
                condition=models.Q(movement_pattern__isnull=False),
                name="exercise_preference_unique_owner_pattern",
            ),
        ]

    @property
    def constraint_type(self):
        if self.preference_type == self.PreferenceType.EXCLUDED:
            return self.ConstraintType.HARD
        return self.ConstraintType.SOFT


class BodyMeasurement(models.Model):
    profile = models.ForeignKey(
        AthleteProfile,
        on_delete=models.CASCADE,
        related_name="body_measurements",
    )
    measured_on = models.DateField(
        validators=[MaxValueValidator(timezone.localdate)],
    )
    weight_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1")), MaxValueValidator(Decimal("700"))],
    )
    provenance = models.CharField(
        max_length=13,
        choices=[(kind.value, kind.name) for kind in Provenance],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("measured_on", "pk")


class AthleteGoal(models.Model):
    class Priority(models.TextChoices):
        PRIMARY = "primary", _("Primary")
        SECONDARY = "secondary", _("Secondary")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        ACHIEVED = "achieved", _("Achieved")
        ABANDONED = "abandoned", _("Abandoned")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="athlete_goals",
    )
    type = models.CharField(max_length=50)
    description = models.TextField(max_length=2000)
    target_metric = models.JSONField(null=True, blank=True)
    priority = models.CharField(
        max_length=9,
        choices=Priority,
        default=Priority.PRIMARY,
    )
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=9,
        choices=Status,
        default=Status.ACTIVE,
    )
    status_changed_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(
                fields=["user", "status", "priority"],
                name="goal_user_status_priority_idx",
            )
        ]


class Injury(models.Model):
    class BodyZone(models.TextChoices):
        NECK = "neck", _("Neck")
        SHOULDER = "shoulder", _("Shoulder")
        ELBOW = "elbow", _("Elbow")
        WRIST = "wrist", _("Wrist")
        HAND = "hand", _("Hand")
        FINGERS = "fingers", _("Fingers")
        BACK = "back", _("Back")
        HIP = "hip", _("Hip")
        KNEE = "knee", _("Knee")
        ANKLE = "ankle", _("Ankle")
        FOOT = "foot", _("Foot")

    class Severity(models.TextChoices):
        MILD = "mild", _("Mild")
        MODERATE = "moderate", _("Moderate")
        SEVERE = "severe", _("Severe")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        RECOVERING = "recovering", _("Recovering")
        RESOLVED = "resolved", _("Resolved")

    class MovementPattern(models.TextChoices):
        PULL = "pull", _("Pull")
        PUSH = "push", _("Push")
        SQUAT = "squat", _("Squat")
        HINGE = "hinge", _("Hinge")
        LUNGE = "lunge", _("Lunge")
        ROTATION = "rotation", _("Rotation")
        ANTI_ROTATION = "anti_rotation", _("Anti-rotation")
        CARRY = "carry", _("Carry")
        LOCOMOTION = "locomotion", _("Locomotion")
        HANG = "hang", _("Hang")
        GRIP = "grip", _("Grip")
        FOOTWORK = "footwork", _("Footwork")

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="injuries",
    )
    description = models.TextField()
    body_zone = models.CharField(max_length=16, choices=BodyZone)
    severity = models.CharField(max_length=8, choices=Severity)
    status = models.CharField(max_length=10, choices=Status, default=Status.ACTIVE)
    restricted_movement_patterns = ArrayField(
        models.CharField(max_length=24, choices=MovementPattern),
        default=list,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status_changed_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["owner", "status", "id"], name="injury_owner_status_idx"),
        ]


class CapabilityMeasurement(models.Model):
    class Dimension(models.TextChoices):
        FINGER_STRENGTH = "finger_strength", _("Finger strength")
        PULL = "pull", _("Pull")
        PUSH = "push", _("Push")
        ENDURANCE = "endurance", _("Endurance")
        POWER = "power", _("Power")
        MOBILITY = "mobility", _("Mobility")
        TECHNIQUE = "technique", _("Technique")

    class Unit(models.TextChoices):
        KILOGRAM = "kg", _("Kilograms")
        POUND = "lb", _("Pounds")
        SECOND = "s", _("Seconds")
        MINUTE = "min", _("Minutes")
        METER = "m", _("Meters")
        NEWTON = "N", _("Newtons")
        DEGREE = "°", _("Degrees")
        REPETITION = "reps", _("Repetitions")
        POINT = "points", _("Points")

    class Confidence(models.TextChoices):
        HIGH = "high", _("High")
        MEDIUM = "medium", _("Medium")
        LOW = "low", _("Low")

    VALUE_MAX_DIGITS = 9
    VALUE_DECIMAL_PLACES = 3

    @classmethod
    def storage_limit(cls) -> Decimal:
        """Largest amount the stored precision can hold."""
        whole = Decimal(10) ** (cls.VALUE_MAX_DIGITS - cls.VALUE_DECIMAL_PLACES)
        return whole - Decimal(1).scaleb(-cls.VALUE_DECIMAL_PLACES)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="capability_measurements",
    )
    dimension = models.CharField(max_length=24, choices=Dimension.choices)
    metric = models.CharField(
        max_length=64,
        validators=[
            RegexValidator(
                METRIC_CODE_PATTERN,
                _("Enter a valid metric code."),
                code="invalid_metric_code",
            )
        ],
    )
    value = models.DecimalField(
        max_digits=VALUE_MAX_DIGITS,
        decimal_places=VALUE_DECIMAL_PLACES,
        validators=[MinValueValidator(Decimal("0"))],
    )
    unit = models.CharField(max_length=8, choices=Unit.choices)
    date = models.DateField(validators=[MaxValueValidator(timezone.localdate)])
    provenance = models.CharField(
        max_length=13, choices=[(kind.value, kind.name) for kind in Provenance]
    )
    confidence = models.CharField(max_length=6, choices=Confidence.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["user", "dimension", "-date"], name="capability_latest_idx"
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(value__gte=Decimal("0")),
                name="capability_measurement_value_non_negative",
            )
        ]
