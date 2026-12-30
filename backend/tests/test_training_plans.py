from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection
from rest_framework.test import APIClient

from apps.training.models import PlanPhase, TrainingPlan
from apps.training.services import activate_plan


PLANS_URL = "/api/training/plans"
PLAN_DATA = {"name": "Temporada", "starts_on": "2027-01-04", "ends_on": "2027-06-27"}
Status = TrainingPlan.Status
Type = PlanPhase.Type

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(username="athlete")


@pytest.fixture
def other():
    return get_user_model().objects.create_user(username="other")


@pytest.fixture
def client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


@pytest.fixture
def plan(athlete):
    return TrainingPlan.objects.create(owner=athlete, **PLAN_DATA)


def make_phase(plan, phase_type, starts_on, ends_on, parent=None):
    return PlanPhase.objects.create(
        plan=plan,
        parent=parent,
        type=phase_type,
        name=phase_type,
        starts_on=starts_on,
        ends_on=ends_on,
    )


@pytest.fixture
def macro(plan):
    return make_phase(plan, Type.MACROCYCLE, "2027-01-04", "2027-03-28")


@pytest.fixture
def meso(plan, macro):
    return make_phase(plan, Type.MESOCYCLE, "2027-01-04", "2027-01-31", macro)


def plan_url(plan):
    return f"{PLANS_URL}/{plan.pk}"


def phases_url(plan):
    return f"{plan_url(plan)}/phases"


def phase_url(phase):
    return f"{phases_url(phase.plan)}/{phase.pk}"


def add_phase(client, plan, phase_type, starts_on, ends_on, parent=None):
    return client.post(
        phases_url(plan),
        {
            "type": phase_type,
            "name": "Fase",
            "starts_on": starts_on,
            "ends_on": ends_on,
            "parent": parent and parent.pk,
        },
        format="json",
    )


def test_new_plans_are_manual_drafts(client, athlete):
    response = client.post(
        PLANS_URL, PLAN_DATA | {"status": "active", "origin": "ai"}, format="json"
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["owner"] == athlete.pk
    assert payload["status"] == "draft"
    assert payload["origin"] == "manual"
    assert client.get(PLANS_URL).json() == [payload]


@pytest.mark.parametrize("status", Status.values)
@pytest.mark.parametrize("origin", TrainingPlan.Origin.values)
def test_exposes_status_and_origin(client, plan, status, origin):
    TrainingPlan.objects.filter(pk=plan.pk).update(status=status, origin=origin)

    payload = client.get(plan_url(plan)).json()

    assert (payload["status"], payload["origin"]) == (status, origin)


def test_plan_cannot_end_before_it_starts(client):
    response = client.post(
        PLANS_URL, PLAN_DATA | {"ends_on": "2027-01-03"}, format="json"
    )

    assert response.status_code == 400
    assert set(response.json()) == {"ends_on"}


def test_plan_access_is_isolated_between_athletes(plan, other, assert_owner_isolation):
    foreign = TrainingPlan.objects.create(owner=other, **PLAN_DATA)

    assert_owner_isolation(
        own=plan,
        foreign=foreign,
        list_url=PLANS_URL,
        own_url=plan_url(plan),
        foreign_url=plan_url(foreign),
        changes=PLAN_DATA,
    )


def test_adds_nested_phases(client, plan):
    parent = None
    created = []
    for phase_type, ends_on in (
        (Type.MACROCYCLE, "2027-03-28"),
        (Type.MESOCYCLE, "2027-01-31"),
        (Type.MICROCYCLE, "2027-01-10"),
    ):
        response = add_phase(client, plan, phase_type, "2027-01-04", ends_on, parent)
        assert response.status_code == 201, response.json()
        assert response.json()["parent"] == (parent and parent.pk)
        created.append(response.json())
        parent = PlanPhase.objects.get(pk=response.json()["id"])

    assert client.get(phases_url(plan)).json() == created


@pytest.mark.parametrize(
    ("starts_on", "ends_on", "fields"),
    [
        ("2027-01-03", "2027-01-31", {"starts_on"}),
        ("2027-03-01", "2027-03-29", {"ends_on"}),
        ("2027-04-01", "2027-04-10", {"starts_on", "ends_on"}),
        ("2027-02-02", "2027-02-01", {"ends_on"}),
    ],
)
def test_child_must_be_within_its_parent(
    client, plan, macro, starts_on, ends_on, fields
):
    response = add_phase(client, plan, Type.MESOCYCLE, starts_on, ends_on, macro)

    assert response.status_code == 400
    assert set(response.json()) == fields


def test_macrocycle_must_be_within_the_plan(client, plan):
    response = add_phase(client, plan, Type.MACROCYCLE, "2027-06-01", "2027-06-28")

    assert response.status_code == 400
    assert response.json() == {
        "ends_on": [
            "La fase debe estar dentro de Temporada (2027-01-04 a 2027-06-27)."
        ]
    }


@pytest.mark.parametrize(
    ("starts_on", "ends_on"),
    [
        ("2027-01-31", "2027-02-28"),
        ("2027-01-10", "2027-01-20"),
        ("2027-01-04", "2027-03-28"),
    ],
)
def test_siblings_cannot_overlap(client, plan, macro, meso, starts_on, ends_on):
    response = add_phase(client, plan, Type.MESOCYCLE, starts_on, ends_on, macro)

    assert response.status_code == 400
    assert set(response.json()) == {"non_field_errors"}


def test_consecutive_siblings_are_allowed(client, plan, macro, meso):
    response = add_phase(
        client, plan, Type.MESOCYCLE, "2027-02-01", "2027-02-28", macro
    )
    assert response.status_code == 201

    changes = {"starts_on": "2027-01-31"}
    phase = PlanPhase.objects.get(pk=response.json()["id"])
    assert client.patch(phase_url(phase), changes, format="json").status_code == 400


def test_macrocycles_of_a_plan_cannot_overlap(client, plan, macro, athlete):
    dates = ("2027-03-28", "2027-04-30")
    assert add_phase(client, plan, Type.MACROCYCLE, *dates).status_code == 400

    another_plan = TrainingPlan.objects.create(owner=athlete, **PLAN_DATA)
    assert add_phase(client, another_plan, Type.MACROCYCLE, *dates).status_code == 201


def test_phases_only_nest_in_the_level_above(client, plan, macro, meso):
    dates = ("2027-02-01", "2027-02-07")
    for phase_type, parent in (
        (Type.MACROCYCLE, macro),
        (Type.MESOCYCLE, None),
        (Type.MESOCYCLE, meso),
        (Type.MICROCYCLE, None),
        (Type.MICROCYCLE, macro),
    ):
        response = add_phase(client, plan, phase_type, *dates, parent)
        assert response.status_code == 400
        assert set(response.json()) == {"parent"}


def test_parent_must_belong_to_the_same_plan(client, athlete, macro):
    another_plan = TrainingPlan.objects.create(owner=athlete, **PLAN_DATA)

    response = add_phase(
        client, another_plan, Type.MESOCYCLE, "2027-02-01", "2027-02-28", macro
    )

    assert response.status_code == 400
    assert set(response.json()) == {"parent"}


def test_shrinking_a_container_cannot_leave_phases_out(client, plan, macro, meso):
    for url, changes in (
        (plan_url(plan), {"ends_on": "2027-03-27"}),
        (plan_url(plan), {"starts_on": "2027-01-05"}),
        (phase_url(macro), {"ends_on": "2027-01-30"}),
        (phase_url(macro), {"starts_on": "2027-01-05"}),
    ):
        response = client.patch(url, changes, format="json")
        assert response.status_code == 400
        assert set(response.json()) == set(changes)

    changes = {"ends_on": "2027-01-31"}
    assert client.patch(phase_url(macro), changes, format="json").status_code == 200
    assert client.patch(plan_url(plan), changes, format="json").status_code == 200


def test_phase_type_cannot_change(client, macro):
    response = client.patch(phase_url(macro), {"type": "mesocycle"}, format="json")

    assert response.status_code == 400
    assert set(response.json()) == {"type"}


def test_deleting_a_phase_deletes_the_ones_it_contains(client, plan, macro, meso):
    assert client.delete(phase_url(macro)).status_code == 204

    assert not plan.phases.exists()


def test_phases_are_isolated_between_athletes(plan, macro, other):
    client = APIClient()
    assert client.get(phases_url(plan)).status_code == 401
    client.force_login(other)

    dates = ("2027-04-01", "2027-04-30")
    assert client.get(phases_url(plan)).status_code == 404
    assert add_phase(client, plan, Type.MACROCYCLE, *dates).status_code == 404
    assert client.get(phase_url(macro)).status_code == 404
    assert client.patch(phase_url(macro), {"name": "X"}).status_code == 404
    assert client.delete(phase_url(macro)).status_code == 404
    assert plan.phases.get() == macro


def test_activating_a_plan_archives_only_the_athletes_active_plan(
    client, athlete, other, plan
):
    active = TrainingPlan.objects.create(
        owner=athlete, status=Status.ACTIVE, **PLAN_DATA
    )
    draft = TrainingPlan.objects.create(owner=athlete, **PLAN_DATA)
    foreign = TrainingPlan.objects.create(
        owner=other, status=Status.ACTIVE, **PLAN_DATA
    )

    # Repeating the request leaves everything as it was.
    for _ in range(2):
        response = client.post(f"{plan_url(plan)}/activate")
        assert response.status_code == 200
        assert response.json()["status"] == "active"

    statuses = dict(TrainingPlan.objects.values_list("pk", "status"))
    assert statuses == {
        plan.pk: Status.ACTIVE,
        active.pk: Status.ARCHIVED,
        draft.pk: Status.DRAFT,
        foreign.pk: Status.ACTIVE,
    }


def test_an_archived_plan_can_be_activated_again(client, plan):
    TrainingPlan.objects.filter(pk=plan.pk).update(status=Status.ARCHIVED)

    assert client.post(f"{plan_url(plan)}/activate").json()["status"] == "active"


def test_cannot_activate_another_athletes_plan(client, other):
    foreign = TrainingPlan.objects.create(owner=other, **PLAN_DATA)

    assert client.post(f"{plan_url(foreign)}/activate").status_code == 404
    foreign.refresh_from_db()
    assert foreign.status == Status.DRAFT


def test_concurrent_activations_leave_one_active_plan(athlete):
    plans = [
        TrainingPlan.objects.create(owner=athlete, **PLAN_DATA) for _ in range(4)
    ]
    barrier = Barrier(len(plans))

    def activate(plan):
        try:
            barrier.wait(timeout=10)
            activate_plan(plan)
        finally:
            connection.close()

    with ThreadPoolExecutor(len(plans)) as executor:
        list(executor.map(activate, plans))

    statuses = sorted(TrainingPlan.objects.values_list("status", flat=True))
    assert statuses == ["active", "archived", "archived", "archived"]


def test_database_rejects_a_second_active_plan(athlete):
    TrainingPlan.objects.create(owner=athlete, status=Status.ACTIVE, **PLAN_DATA)

    with pytest.raises(IntegrityError):
        TrainingPlan.objects.create(owner=athlete, status=Status.ACTIVE, **PLAN_DATA)
