from typing import ClassVar

import pytest
from django.contrib.auth import get_user_model
from django.db import connection, models
from django.urls import reverse
from rest_framework.routers import SimpleRouter
from rest_framework.serializers import ModelSerializer
from rest_framework.test import APIClient

from apps.identity.models import OwnedModel
from apps.identity.viewsets import OwnedModelViewSet


class AthleteRecord(OwnedModel):
    label = models.CharField(max_length=100)
    objects: ClassVar[models.Manager["AthleteRecord"]] = models.Manager()

    class Meta:
        app_label = "ownership_tests"


class AthleteRecordSerializer(ModelSerializer[AthleteRecord]):
    class Meta:
        model = AthleteRecord
        fields = ("id", "label", "owner")
        extra_kwargs = {"owner": {"required": False}}


class AthleteRecordViewSet(OwnedModelViewSet[AthleteRecord]):
    queryset = AthleteRecord.objects.all()
    serializer_class = AthleteRecordSerializer


router = SimpleRouter()
router.register("records", AthleteRecordViewSet)
urlpatterns = router.urls

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def records(settings):
    settings.ROOT_URLCONF = __name__
    with connection.schema_editor() as editor:
        editor.create_model(AthleteRecord)
    try:
        users = get_user_model().objects
        yield (
            AthleteRecord.objects.create(owner=users.create_user(username="athlete-a"), label="A"),
            AthleteRecord.objects.create(owner=users.create_user(username="athlete-b"), label="B"),
        )
    finally:
        with connection.schema_editor() as editor:
            editor.delete_model(AthleteRecord)


def test_viewset_isolates_records_between_athletes(records, assert_owner_isolation):
    foreign, own = records
    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=reverse("athleterecord-list"),
        own_url=reverse("athleterecord-detail", args=[own.pk]),
        foreign_url=reverse("athleterecord-detail", args=[foreign.pk]),
        changes={"label": "Updated"},
    )


def test_viewset_assigns_and_preserves_the_authenticated_owner(records):
    foreign, own = records
    client = APIClient()
    list_url = reverse("athleterecord-list")
    assert client.get(list_url).status_code == 401
    client.force_login(own.owner)

    response = client.post(list_url, {"label": "Created", "owner": foreign.owner_id}, format="json")
    assert response.status_code == 201
    created = AthleteRecord.objects.get(pk=response.json()["id"])
    assert created.owner == own.owner

    detail_url = reverse("athleterecord-detail", args=[created.pk])
    changes = {"label": "Updated", "owner": foreign.owner_id}
    assert client.patch(detail_url, changes, format="json").status_code == 200
    created.refresh_from_db()
    assert created.owner == own.owner
    assert created.label == "Updated"

    assert client.delete(detail_url).status_code == 204
    assert not AthleteRecord.objects.filter(pk=created.pk).exists()
