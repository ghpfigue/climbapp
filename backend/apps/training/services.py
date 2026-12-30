from django.contrib.auth import get_user_model
from django.db import transaction

from .models import TrainingPlan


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
