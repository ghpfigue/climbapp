from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from django.contrib.auth.models import AbstractBaseUser
from django.db import models

from shared_kernel.measurements import Provenance

from .models import CapabilityMeasurement

EVIDENCE_TIERS = (
    (Provenance.MEASURED,),
    (Provenance.SELF_REPORTED, Provenance.IMPORTED, Provenance.CALCULATED),
    (Provenance.ESTIMATED, Provenance.AI_INFERRED, Provenance.UNKNOWN),
)


class Status(models.TextChoices):
    KNOWN = "known", "Known"
    UNKNOWN = "unknown", "Unknown"


@dataclass(frozen=True, slots=True)
class CapabilityState:
    dimension: str
    status: Status
    current: CapabilityMeasurement | None


def evidence_rank(provenance: str) -> int:
    for rank, tier in enumerate(reversed(EVIDENCE_TIERS)):
        if provenance in tier:
            return rank
    raise ValueError(f"Unknown provenance: {provenance!r}")


def _preference(measurement: CapabilityMeasurement) -> tuple[int, date, int]:
    return (
        evidence_rank(measurement.provenance),
        measurement.date,
        measurement.pk,
    )


def select_current(
    measurements: Iterable[CapabilityMeasurement],
) -> dict[str, CapabilityMeasurement]:
    """Pick the value in force per dimension.

    Stronger evidence wins first: measured records, then self-reported,
    imported and calculated ones, then estimated, AI-inferred and unknown
    ones. Within the same tier the latest observation date wins, and on the
    same date the latest registration wins.
    """
    current: dict[str, CapabilityMeasurement] = {}
    for measurement in measurements:
        incumbent = current.get(measurement.dimension)
        if incumbent is None or _preference(measurement) > _preference(incumbent):
            current[measurement.dimension] = measurement
    return current


def capability_states(user: AbstractBaseUser) -> list[CapabilityState]:
    current = select_current(
        CapabilityMeasurement.objects.filter(user_id=user.pk)
    )
    return [
        CapabilityState(
            dimension,
            Status.KNOWN if dimension in current else Status.UNKNOWN,
            current.get(dimension),
        )
        for dimension in CapabilityMeasurement.Dimension.values
    ]
