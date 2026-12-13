from django.contrib.postgres.fields import ArrayField
from django.db import models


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
