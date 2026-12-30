from typing import TypeVar

from django.db import transaction
from django.db.models import Model
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.identity.viewsets import OwnedModelViewSet

from .models import (
    PlannedSession,
    PlanPhase,
    PrescribedExercise,
    TrainingPlan,
    TrainingSession,
)
from .serializers import (
    PlannedSessionSerializer,
    PlanPhaseSerializer,
    PrescribedExerciseSerializer,
    PrescriptionOrderSerializer,
    TrainingPlanSerializer,
    TrainingSessionSerializer,
)
from .services import (
    activate_plan,
    arrange_prescriptions,
    close_gaps,
    next_position,
)


Content = TypeVar("Content", bound=Model)


def lock_plan(request, pk) -> TrainingPlan:
    """Serialize writes to a plan and its contents, so validated dates remain valid."""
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


def path_ids(*names):
    """Document the ids of the containers in the path of a nested ViewSet."""
    return extend_schema_view(
        **{
            action_name: extend_schema(
                parameters=[
                    OpenApiParameter(name, OpenApiTypes.INT, OpenApiParameter.PATH)
                    for name in names
                ]
            )
            for action_name in (
                "list",
                "create",
                "retrieve",
                "update",
                "partial_update",
                "destroy",
            )
        }
    )


class PlanContentViewSet(ModelViewSet[Content]):
    """Base for what belongs to a plan of the athlete. Every write locks the plan."""

    lookup_value_regex = r"\d+"
    plan: TrainingPlan | None = None

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.enter_plan(
            get_object_or_404(TrainingPlan, pk=kwargs["plan_pk"], owner=request.user)
        )

    def enter_plan(self, plan: TrainingPlan) -> None:
        """Set the plan. Called again with the locked one before writing."""
        self.plan = plan

    def get_queryset(self):
        if self.plan is None:  # Schema generation has no plan.
            return super().get_queryset().none()
        return self.filter_contents(super().get_queryset())

    def filter_contents(self, queryset):
        return queryset.filter(plan=self.plan)

    def get_serializer_context(self):
        return super().get_serializer_context() | {"plan": self.plan}

    def perform_create(self, serializer):
        serializer.save(plan=self.plan)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self.enter_plan(lock_plan(request, kwargs["plan_pk"]))
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.enter_plan(lock_plan(request, kwargs["plan_pk"]))
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        self.enter_plan(lock_plan(request, kwargs["plan_pk"]))
        return super().destroy(request, *args, **kwargs)


@path_ids("plan_pk")
class PlanPhaseViewSet(PlanContentViewSet[PlanPhase]):
    """The phases of a plan as a flat list; `parent` gives the nesting."""

    queryset = PlanPhase.objects.all()
    serializer_class = PlanPhaseSerializer


@path_ids("plan_pk")
class PlannedSessionViewSet(PlanContentViewSet[PlannedSession]):
    """The sessions of a plan by date, with their exercises."""

    queryset = PlannedSession.objects.prefetch_related("prescriptions")
    serializer_class = PlannedSessionSerializer


@path_ids("plan_pk", "session_pk")
class PrescribedExerciseViewSet(PlanContentViewSet[PrescribedExercise]):
    """The exercises of a planned session, in the order to perform them."""

    queryset = PrescribedExercise.objects.all()
    serializer_class = PrescribedExerciseSerializer
    session: PlannedSession

    def enter_plan(self, plan):
        super().enter_plan(plan)
        self.session = get_object_or_404(
            PlannedSession, pk=self.kwargs["session_pk"], plan=plan
        )

    def filter_contents(self, queryset):
        return queryset.filter(session=self.session)

    def perform_create(self, serializer):
        block = serializer.validated_data.get("block", PrescribedExercise.Block.MAIN)
        serializer.save(
            session=self.session, position=next_position(self.session, block)
        )

    def perform_update(self, serializer):
        previous = serializer.instance.block
        block = serializer.validated_data.get("block", previous)
        if block == previous:
            serializer.save()
            return
        serializer.save(position=next_position(self.session, block))
        close_gaps(self.session, previous)

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        close_gaps(self.session, instance.block)

    @extend_schema(
        parameters=[
            OpenApiParameter(name, OpenApiTypes.INT, OpenApiParameter.PATH)
            for name in ("plan_pk", "session_pk")
        ],
        request=PrescriptionOrderSerializer,
        responses=PrescribedExerciseSerializer(many=True),
    )
    @action(detail=False, methods=["put"])
    @transaction.atomic
    def order(self, request, *args, **kwargs):
        """Set the block and order of every exercise of the session."""
        self.enter_plan(lock_plan(request, kwargs["plan_pk"]))
        order = PrescriptionOrderSerializer(
            data=request.data, context={"session": self.session}
        )
        order.is_valid(raise_exception=True)
        arrange_prescriptions(self.session, order.validated_data)
        return Response(self.get_serializer(self.get_queryset(), many=True).data)


class TrainingSessionViewSet(OwnedModelViewSet[TrainingSession]):
    queryset = TrainingSession.objects.prefetch_related("sets")
    serializer_class = TrainingSessionSerializer
