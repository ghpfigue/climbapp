from functools import cached_property

from django.db.models import Q
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView

from apps.profile.models import ExercisePreference

from .models import Exercise
from .serializers import ExerciseFiltersSerializer, ExerciseSerializer


class ExerciseListView(ListAPIView):
    queryset = Exercise.objects.prefetch_related("precautions", "parameters")
    serializer_class = ExerciseSerializer

    @cached_property
    def filters(self):
        serializer = ExerciseFiltersSerializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def get_queryset(self):
        queryset = super().get_queryset()
        if capacity := self.filters.get("capacity"):
            queryset = queryset.filter(
                Q(primary_capacities__contains=[capacity])
                | Q(secondary_capacities__contains=[capacity])
            )
        if pattern := self.filters.get("pattern"):
            queryset = queryset.filter(movement_patterns__contains=[pattern])
        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if language := self.filters.get("language"):
            context["language"] = language
        if self.request.user.is_authenticated:
            exclusions = ExercisePreference.objects.filter(
                owner=self.request.user,
                preference_type=ExercisePreference.PreferenceType.EXCLUDED,
            ).values_list("exercise_id", "movement_pattern")
            context["excluded_exercise_ids"] = {
                exercise_id for exercise_id, _pattern in exclusions if exercise_id is not None
            }
            context["excluded_movement_patterns"] = {
                pattern for _exercise_id, pattern in exclusions if pattern is not None
            }
        return context

    @extend_schema(
        summary="List exercises",
        parameters=[ExerciseFiltersSerializer],
        responses={
            200: ExerciseSerializer(many=True),
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
