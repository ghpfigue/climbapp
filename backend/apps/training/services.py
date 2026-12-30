from collections.abc import Iterable, Mapping

from django.contrib.auth import get_user_model
from django.db import transaction

from .models import PlannedSession, PrescribedExercise, TrainingPlan


@transaction.atomic
def activate_plan(plan: TrainingPlan) -> TrainingPlan:
    """Make it the only active plan of its owner, archiving the previous one."""
    # Serialize activations, so concurrent ones cannot both end up active.
    get_user_model().objects.select_for_update().get(pk=plan.owner_id)
    plan = TrainingPlan.objects.select_for_update().get(pk=plan.pk)
    if plan.status == TrainingPlan.Status.ACTIVE:
        return plan

    active_plans = TrainingPlan.objects.filter(
        owner=plan.owner_id, status=TrainingPlan.Status.ACTIVE
    )
    for previous in active_plans.select_for_update():
        previous.status = TrainingPlan.Status.ARCHIVED
        previous.save(update_fields=["status", "updated_at"])
    plan.status = TrainingPlan.Status.ACTIVE
    plan.save(update_fields=["status", "updated_at"])
    return plan


@transaction.atomic
def arrange_prescriptions(
    session: PlannedSession, blocks: Mapping[str, Iterable[int]]
) -> None:
    """Place the prescriptions in the given blocks and order, numbering them from 1.

    Blocks that are not given stay as they are. The plan must be locked.
    """
    prescriptions = {item.pk: item for item in session.prescriptions.all()}
    for block, ids in blocks.items():
        for position, pk in enumerate(ids, start=1):
            prescription = prescriptions[pk]
            if (prescription.block, prescription.position) != (block, position):
                prescription.block, prescription.position = block, position
                prescription.save(update_fields=["block", "position", "updated_at"])


def close_gaps(session: PlannedSession, block: str) -> None:
    """Renumber a block after a prescription left it."""
    ids = session.prescriptions.filter(block=block).values_list("pk", flat=True)
    arrange_prescriptions(session, {block: list(ids)})


def next_position(session: PlannedSession, block: str) -> int:
    return PrescribedExercise.objects.filter(session=session, block=block).count() + 1
