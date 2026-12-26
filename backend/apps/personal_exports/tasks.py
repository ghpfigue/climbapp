import json
import logging

from celery import shared_task
from django.core.serializers.json import DjangoJSONEncoder
from django.utils import timezone

from .models import PersonalExport
from .registry import collect_personal_data


logger = logging.getLogger(__name__)


@shared_task(name="climbapp.personal_exports.generate", ignore_result=True, acks_late=True)
def generate_personal_export(export_id: str) -> None:
    pending = PersonalExport.objects.filter(pk=export_id, status=PersonalExport.Status.PENDING)
    job = pending.filter(expires_at__gt=timezone.now()).select_related("owner").first()
    if job is None:
        return

    try:
        content = json.dumps(collect_personal_data(job.owner), cls=DjangoJSONEncoder, allow_nan=False)
    except Exception as exc:
        if pending.update(status=PersonalExport.Status.FAILED):
            logger.error("Personal export generation failed (%s)", type(exc).__name__)
        return

    pending.filter(expires_at__gt=timezone.now()).update(
        status=PersonalExport.Status.READY, content=content
    )


@shared_task(name="climbapp.personal_exports.purge_expired", ignore_result=True)
def purge_expired_exports() -> None:
    PersonalExport.objects.filter(expires_at__lte=timezone.now()).delete()
