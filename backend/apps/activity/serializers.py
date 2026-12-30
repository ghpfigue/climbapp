from django.db import transaction
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.scheduling.completions import resolve_completion
from apps.scheduling.serializers import CompletedOccurrenceSerializer

from .models import DEFAULT_SOURCE, GeneralActivity


class GeneralActivitySerializer(serializers.ModelSerializer):
    occurrence = CompletedOccurrenceSerializer(
        source="completion",
        required=False,
        allow_null=True,
        help_text="Schedule occurrence that this activity completes. Null unlinks it.",
    )

    class Meta:
        model = GeneralActivity
        fields = [
            "id",
            "owner",
            "type",
            "date",
            "duration_s",
            "distance_m",
            "rpe",
            "provenance",
            "source",
            "external_id",
            "occurrence",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "date": {"help_text": "Civil date of the activity. It cannot be in the future."},
            "duration_s": {"help_text": "Duration in seconds."},
            "distance_m": {"help_text": "Distance in meters, if it applies."},
            "rpe": {
                "help_text": "Intensity as rating of perceived exertion, from 1 to 10. "
                "Null means unknown."
            },
            "provenance": {
                "help_text": "Where the data comes from. self_reported: entered manually. "
                "measured: recorded by a device."
            },
            "source": {
                "allow_blank": False,
                "help_text": "Provider or device that identifies the activity.",
            },
            "external_id": {
                "allow_blank": False,
                "allow_null": True,
                "required": False,
                "help_text": "Identifier in the source, used with it to reject duplicates.",
            },
        }

    def validate_occurrence(self, reference):
        if reference is None:
            return None
        return resolve_completion(
            self.context["request"].user,
            reference,
            current=self.instance.completion if self.instance else None,
        )

    def validate(self, attrs):
        source = attrs.get("source", getattr(self.instance, "source", DEFAULT_SOURCE))
        external_id = attrs.get(
            "external_id", getattr(self.instance, "external_id", None)
        )
        if external_id is not None:
            duplicates = GeneralActivity.objects.filter(
                owner=self.context["request"].user,
                source=source,
                external_id=external_id,
            )
            if self.instance is not None:
                duplicates = duplicates.exclude(pk=self.instance.pk)
            if duplicates.exists():
                raise serializers.ValidationError(
                    {"external_id": _("This activity is already recorded.")}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        self.save_completion(validated_data)
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        previous = instance.completion
        self.save_completion(validated_data)
        instance = super().update(instance, validated_data)
        if previous is not None and previous != instance.completion:
            previous.delete()
        return instance

    def save_completion(self, validated_data):
        completion = validated_data.get("completion")
        if completion is not None and completion.pk is None:
            completion.save()
