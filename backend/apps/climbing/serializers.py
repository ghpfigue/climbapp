from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.resources.models import Location

from .models import DEFAULT_SOURCE, ClimbingSession


class AthleteLocationField(serializers.PrimaryKeyRelatedField):
    def get_queryset(self):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return Location.objects.none()
        return Location.objects.filter(owner=request.user, is_archived=False)


class ClimbingSessionSerializer(serializers.ModelSerializer):
    location = AthleteLocationField(queryset=Location.objects.none())

    class Meta:
        model = ClimbingSession
        fields = [
            "id",
            "owner",
            "date",
            "location",
            "environment",
            "disciplines",
            "duration_s",
            "rpe",
            "source",
            "external_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "date": {"help_text": "Civil date of the climbing session."},
            "duration_s": {"help_text": "Session duration in seconds."},
            "rpe": {"help_text": "Session rating of perceived exertion, from 1 to 10."},
            "source": {"allow_blank": False},
            "external_id": {
                "allow_blank": False,
                "allow_null": True,
                "required": False,
                "help_text": "External identifier used with source to deduplicate imports.",
            },
        }

    def validate_disciplines(self, disciplines):
        if not disciplines:
            raise serializers.ValidationError(_("Select at least one discipline."))
        return disciplines

    def validate(self, attrs):
        source = attrs.get(
            "source",
            self.instance.source if self.instance else DEFAULT_SOURCE,
        )
        external_id = attrs.get(
            "external_id",
            self.instance.external_id if self.instance else None,
        )
        if external_id is not None:
            sessions = ClimbingSession.objects.filter(
                owner=self.context["request"].user,
                source=source,
                external_id=external_id,
            )
            if self.instance is not None:
                sessions = sessions.exclude(pk=self.instance.pk)
            if sessions.exists():
                raise serializers.ValidationError(
                    {
                        "external_id": _(
                            "This external session has already been imported."
                        )
                    }
                )
        return attrs
