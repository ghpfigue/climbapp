from django.db import transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.identity.viewsets import OwnedModelViewSet

from .models import PlanPhase, TrainingPlan, TrainingSession
from .serializers import (
    PlanPhaseSerializer,
    TrainingPlanSerializer,
    TrainingSessionSerializer,
)
from .services import activate_plan


def lock_plan(request, pk) -> TrainingPlan:
    """Serialize writes to a plan and its phases, so validated dates remain valid."""
    return get_object_or_404(
        TrainingPlan.objects.select_for_update(), pk=pk, owner=request.user
    )


class TrainingPlanViewSet(OwnedModelViewSet[TrainingPlan]):
    queryset = TrainingPlan.objects.all()
    serializer_class = TrainingPlanSerializer
    lookup_value_regex = r"\d+"

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        lock_plan(request, kwargs["pk"])
        return super().update(request, *args, **kwargs)

    @extend_schema(request=None, responses=TrainingPlanSerializer)
    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        """Activate the plan and archive the one that was active."""
        plan = activate_plan(self.get_object())
        return Response(self.get_serializer(plan).data)


@extend_schema_view(
    **{
        name: extend_schema(
            parameters=[
                OpenApiParameter("plan_pk", OpenApiTypes.INT, OpenApiParameter.PATH)
            ]
        )
        for name in (
            "list",
            "create",
            "retrieve",
            "update",
            "partial_update",
            "destroy",
        )
    }
)
class PlanPhaseViewSet(ModelViewSet[PlanPhase]):
    """The phases of a plan as a flat list; `parent` gives the nesting."""

    queryset = PlanPhase.objects.all()
    serializer_class = PlanPhaseSerializer
    lookup_value_regex = r"\d+"
    plan: TrainingPlan | None = None

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.plan = get_object_or_404(
            TrainingPlan, pk=kwargs["plan_pk"], owner=request.user
        )

    def get_queryset(self):
        if self.plan is None:  # Schema generation has no plan.
            return super().get_queryset().none()
        return super().get_queryset().filter(plan=self.plan)

    def get_serializer_context(self):
        return super().get_serializer_context() | {"plan": self.plan}

    def perform_create(self, serializer):
        serializer.save(plan=self.plan)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self.plan = lock_plan(request, kwargs["plan_pk"])
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.plan = lock_plan(request, kwargs["plan_pk"])
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        self.plan = lock_plan(request, kwargs["plan_pk"])
        return super().destroy(request, *args, **kwargs)


class TrainingSessionViewSet(OwnedModelViewSet[TrainingSession]):
    queryset = TrainingSession.objects.prefetch_related("sets")
    serializer_class = TrainingSessionSerializer
