from django.contrib.auth import get_user_model
from django.contrib.auth.base_user import AbstractBaseUser
from django.db import transaction
from django.utils import timezone

from .models import Consent, ConsentStatus
from .notices import CURRENT_NOTICES


class ConsentVersionChanged(Exception):
    pass


def has_consent(owner: AbstractBaseUser, consent_type: str) -> bool:
    notice = CURRENT_NOTICES.get(consent_type)
    if notice is None or owner.pk is None:
        return False
    return Consent.objects.filter(
        owner_id=owner.pk, type=consent_type, version=notice.version, status=ConsentStatus.GRANTED
    ).exists()


def _lock_owner(owner: AbstractBaseUser) -> None:
    # Lock the owner even before their first grant to serialize changes for that account.
    get_user_model()._default_manager.select_for_update().get(pk=owner.pk)


def _latest(owner: AbstractBaseUser, consent_type: str) -> Consent | None:
    return Consent.objects.filter(owner_id=owner.pk, type=consent_type).order_by("-pk").first()


def _set_status(consent: Consent, status: ConsentStatus) -> None:
    consent.status = status
    consent.status_changed_at = timezone.now()
    consent.save(update_fields=["status", "status_changed_at"])


@transaction.atomic
def list_consents(owner: AbstractBaseUser) -> dict[str, Consent]:
    _lock_owner(owner)
    records = Consent.objects.filter(owner_id=owner.pk).order_by("type", "-pk").distinct("type")
    latest = {consent.type: consent for consent in records}
    for consent_type, notice in CURRENT_NOTICES.items():
        consent = latest.get(consent_type)
        if (
            consent is not None
            and consent.status == ConsentStatus.GRANTED
            and consent.version != notice.version
        ):
            _set_status(consent, ConsentStatus.OUTDATED)
    return latest


@transaction.atomic
def grant_consent(owner: AbstractBaseUser, consent_type: str, version: int) -> Consent:
    notice = CURRENT_NOTICES[consent_type]
    if version != notice.version:
        raise ConsentVersionChanged

    _lock_owner(owner)
    previous = _latest(owner, consent_type)
    if previous is not None and previous.status == ConsentStatus.GRANTED:
        if previous.version == version:
            return previous
        _set_status(previous, ConsentStatus.OUTDATED)

    now = timezone.now()
    return Consent.objects.create(
        owner_id=owner.pk,
        type=consent_type,
        version=version,
        text=notice.text,
        status=ConsentStatus.GRANTED,
        granted_at=now,
        status_changed_at=now,
    )


@transaction.atomic
def revoke_consent(owner: AbstractBaseUser, consent_type: str) -> Consent | None:
    _lock_owner(owner)
    consent = _latest(owner, consent_type)
    if consent is not None and consent.status != ConsentStatus.REVOKED:
        _set_status(consent, ConsentStatus.REVOKED)
    return consent
