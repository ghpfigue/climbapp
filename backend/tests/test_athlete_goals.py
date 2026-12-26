from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.test import Client, override_settings

from apps.profile.models import AthleteGoal


GOALS_URL = "/api/profile/goals"
GOAL_DATA = {
    "type": "finger_strength",
    "description": "Mantener una suspensión máxima durante 20 segundos.",
    "target_metric": {"name": "max_hang", "value": 20, "unit": "s"},
    "priority": "primary",
    "target_date": "2027-06-30",
}

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def create_goal(client, data=None, **kwargs):
    return client.post(
        GOALS_URL,
        data or GOAL_DATA,
        content_type="application/json",
        **kwargs,
    )


def patch_goal(client, goal_id, data, **kwargs):
    return client.patch(
        f"{GOALS_URL}/{goal_id}",
        data,
        content_type="application/json",
        **kwargs,
    )


def test_creates_an_active_goal_with_an_observable_metric(client, athlete):
    response = create_goal(client, GOAL_DATA | {"status": "abandoned"})

    assert response.status_code == 201
    payload = response.json()
    assert payload == GOAL_DATA | {
        "id": payload["id"],
        "status": "active",
        "status_changed_at": payload["status_changed_at"],
        "created_at": payload["created_at"],
        "updated_at": payload["updated_at"],
    }
    goal = AthleteGoal.objects.get(pk=payload["id"])
    assert goal.user == athlete
    assert goal.status == AthleteGoal.Status.ACTIVE
    assert goal.target_metric == GOAL_DATA["target_metric"]
    assert goal.target_date == date(2027, 6, 30)
    assert client.get(GOALS_URL).json() == [payload]


def test_optional_metric_and_target_date_can_be_omitted_and_cleared(client, athlete):
    response = create_goal(
        client,
        {
            "type": "technique",
            "description": "Mejorar la precisión de los apoyos.",
            "priority": "secondary",
        },
    )

    assert response.status_code == 201
    goal_id = response.json()["id"]
    assert response.json()["target_metric"] is None
    assert response.json()["target_date"] is None

    response = patch_goal(
        client,
        goal_id,
        {"target_metric": "20 apoyos precisos", "target_date": "2027-08-01"},
    )
    assert response.status_code == 200
    assert response.json()["target_metric"] == "20 apoyos precisos"
    response = patch_goal(client, goal_id, {"target_metric": None, "target_date": None})
    assert response.status_code == 200
    assert response.json()["target_metric"] is None
    assert response.json()["target_date"] is None


@override_settings(PROFILE_MAX_ACTIVE_PRIMARY_GOALS=2)
def test_third_active_primary_goal_reports_the_configured_conflict(client, athlete):
    first = create_goal(client).json()
    create_goal(client, GOAL_DATA | {"description": "Otro objetivo primario."})

    response = create_goal(client, GOAL_DATA | {"description": "Tercer objetivo."})

    assert response.status_code == 409
    assert response.json() == {
        "detail": "You can have at most 2 active primary goals.",
        "code": "primary_goal_limit_reached",
        "limit": 2,
    }
    assert AthleteGoal.objects.filter(user=athlete).count() == 2

    response = create_goal(client, GOAL_DATA | {"priority": "secondary"})
    assert response.status_code == 201

    assert patch_goal(client, first["id"], {"status": "achieved"}).status_code == 200
    response = create_goal(client, GOAL_DATA | {"description": "Nuevo primario."})
    assert response.status_code == 201


@override_settings(PROFILE_MAX_ACTIVE_PRIMARY_GOALS=2)
def test_primary_limit_applies_when_promoting_or_reactivating(client, athlete):
    first = create_goal(client).json()
    create_goal(client, GOAL_DATA | {"description": "Otro objetivo primario."})
    secondary = create_goal(client, GOAL_DATA | {"priority": "secondary"}).json()

    response = patch_goal(client, secondary["id"], {"priority": "primary"})
    assert response.status_code == 409
    secondary_from_db = AthleteGoal.objects.get(pk=secondary["id"])
    assert secondary_from_db.priority == AthleteGoal.Priority.SECONDARY

    assert patch_goal(client, first["id"], {"status": "abandoned"}).status_code == 200
    assert patch_goal(client, secondary["id"], {"priority": "primary"}).status_code == 200
    response = patch_goal(client, first["id"], {"status": "active"})
    assert response.status_code == 409
    assert AthleteGoal.objects.get(pk=first["id"]).status == AthleteGoal.Status.ABANDONED


def test_achieved_and_abandoned_goals_remain_in_history(client, athlete):
    achieved = create_goal(client).json()
    abandoned = create_goal(client, GOAL_DATA | {"priority": "secondary"}).json()
    previous_change = AthleteGoal.objects.get(pk=achieved["id"]).status_changed_at

    response = patch_goal(client, achieved["id"], {"status": "achieved"})
    assert response.status_code == 200
    assert response.json()["status"] == "achieved"
    assert AthleteGoal.objects.get(pk=achieved["id"]).status_changed_at > previous_change
    assert patch_goal(client, abandoned["id"], {"status": "abandoned"}).status_code == 200

    assert {item["id"] for item in client.get(GOALS_URL).json()} == {
        achieved["id"],
        abandoned["id"],
    }
    assert client.get(GOALS_URL, {"status": "active"}).json() == []
    assert [item["id"] for item in client.get(GOALS_URL, {"status": "achieved"}).json()] == [
        achieved["id"]
    ]
    assert [
        item["id"] for item in client.get(GOALS_URL, {"status": "abandoned"}).json()
    ] == [abandoned["id"]]
    assert AthleteGoal.objects.filter(user=athlete).count() == 2


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("type", ""),
        ("description", ""),
        ("priority", "unknown"),
        ("target_date", "not-a-date"),
    ],
)
def test_rejects_invalid_goals_without_saving(client, athlete, field, value):
    response = create_goal(client, GOAL_DATA | {field: value})

    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert not AthleteGoal.objects.filter(user=athlete).exists()


def test_rejects_unknown_status_and_history_filter(client, athlete):
    goal = create_goal(client).json()

    response = patch_goal(client, goal["id"], {"status": "deleted"})
    assert response.status_code == 400
    assert set(response.json()) == {"status"}
    assert client.get(GOALS_URL, {"status": "deleted"}).status_code == 400


def test_goals_are_scoped_to_the_authenticated_user(client, athlete):
    other = get_user_model().objects.create_user(username="other")
    other_goal = AthleteGoal.objects.create(
        user=other,
        type="endurance",
        description="Objetivo privado de otra persona.",
    )

    assert client.get(GOALS_URL).json() == []
    assert patch_goal(client, other_goal.pk, {"status": "achieved"}).status_code == 404
    response = create_goal(client, GOAL_DATA | {"user": other.pk})
    assert response.status_code == 201
    assert AthleteGoal.objects.get(pk=response.json()["id"]).user == athlete
    other_goal.refresh_from_db()
    assert other_goal.status == AthleteGoal.Status.ACTIVE


def test_goal_endpoints_require_authentication_and_mutations_require_csrf(athlete):
    anonymous = Client()
    assert anonymous.get(GOALS_URL).status_code == 401
    assert create_goal(anonymous).status_code == 401

    browser = Client(enforce_csrf_checks=True)
    browser.force_login(athlete)
    assert create_goal(browser).status_code == 403
    browser.get("/api/auth/csrf")
    token = browser.cookies["csrftoken"].value
    response = create_goal(browser, headers={"X-CSRFToken": token})
    assert response.status_code == 201
    assert patch_goal(
        browser,
        response.json()["id"],
        {"status": "achieved"},
    ).status_code == 403
