from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.db.models import RestrictedError
from django.utils import timezone
from rest_framework.test import APIClient

from apps.exercises.models import Exercise, ExerciseParameter
from apps.training.models import PerformedSet, TrainingSession


SESSIONS_URL = "/api/training/sessions"
PASSWORD = "Athlete passphrase 35!"
Code = ExerciseParameter.Code

pytestmark = pytest.mark.django_db(transaction=True)


def build_exercise(name, *parameters):
    exercise = Exercise.objects.create(
        name_es=name,
        description_es=name,
        objectives=["Fuerza"],
        primary_capacities=[Exercise.Capacity.STRENGTH],
        movement_patterns=[Exercise.MovementPattern.PULL],
        minimum_experience=Exercise.Experience.BEGINNER,
        intensity=Exercise.Intensity.HIGH,
    )
    for code, attrs in parameters:
        ExerciseParameter.objects.create(exercise=exercise, code=code, **attrs)
    return exercise


@pytest.fixture
def pull_up():
    return build_exercise(
        "Dominadas",
        (Code.SETS, {"required": True}),
        (Code.REPS, {"required": True, "max_value": Decimal(30)}),
        (Code.LOAD, {"max_value": Decimal(40)}),
        (Code.RPE, {}),
        (Code.TEMPO, {}),
    )


@pytest.fixture
def hang():
    return build_exercise(
        "Suspensión",
        (Code.DURATION, {"required": True}),
        (Code.EDGE, {}),
        (Code.GRIP, {"allowed_values": ["open_hand", "half_crimp"]}),
    )


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(username="athlete", password=PASSWORD)


@pytest.fixture
def client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


def log(exercise, **metrics):
    return {"exercise": exercise.pk, "metrics": metrics}


def post(client, *sets, **fields):
    return client.post(
        SESSIONS_URL, {"date": "2026-12-20", "sets": sets, **fields}, format="json"
    )


def session_url(payload):
    return f"{SESSIONS_URL}/{payload['id']}"


def test_logs_an_ad_hoc_session_with_its_sets_in_order_and_canonical_units(
    athlete, client, pull_up, hang
):
    response = post(
        client,
        log(pull_up, reps=5, load={"value": 10, "unit": "lb"}, rpe=8.5, tempo="3-1-1-0"),
        log(hang, duration={"value": "0.5", "unit": "min"}, edge=20, grip="half_crimp"),
        log(pull_up, reps=4.0, load=None),
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["owner"] == athlete.pk
    assert payload["planned_session"] is None
    assert [(s["position"], s["exercise"], s["metrics"]) for s in payload["sets"]] == [
        (
            1,
            pull_up.pk,
            {"reps": 5, "load": "4.535924", "rpe": "8.5", "tempo": "3-1-1-0"},
        ),
        (2, hang.pk, {"duration": "30", "edge": "20", "grip": "half_crimp"}),
        (3, pull_up.pk, {"reps": 4}),
    ]
    assert client.get(SESSIONS_URL).json() == [payload]
    assert client.get(session_url(payload)).json() == payload


def test_validates_every_set_against_its_exercise(client, pull_up, hang):
    response = post(
        client,
        log(pull_up, reps=5),
        log(pull_up, reps=31, grip="half_crimp"),
        log(pull_up, sets=3),
        log(hang, duration="1e999999999"),
        {"exercise": hang.pk + 100, "metrics": {}},
    )

    assert response.status_code == 400
    errors = response.json()["sets"]
    assert errors[0] == {}
    assert set(errors[1]["metrics"]) == {"reps", "grip"}
    assert set(errors[2]["metrics"]) == {"reps", "sets"}
    assert set(errors[3]["metrics"]) == {"duration"}
    assert set(errors[4]) == {"exercise"}
    assert not TrainingSession.objects.exists()


def test_keeps_the_link_to_the_planned_session_when_the_execution_changes(
    client, pull_up
):
    payload = post(client, log(pull_up, reps=5), planned_session=42).json()
    assert payload["planned_session"] == 42

    response = client.patch(
        session_url(payload),
        {"date": "2026-12-19", "sets": [log(pull_up, reps=3)]},
        format="json",
    )

    assert response.status_code == 200
    session = TrainingSession.objects.get()
    assert session.planned_session_id == 42
    assert session.date == date(2026, 12, 19)


def test_adds_session_feedback_as_self_reported_without_touching_the_sets(
    client, pull_up
):
    payload = post(client, log(pull_up, reps=5)).json()
    feedback = {"rpe": 8, "duration_s": 3600, "pain_notes": "Molestia en el codo."}

    response = client.patch(
        session_url(payload), feedback | {"provenance": "measured"}, format="json"
    )

    assert response.status_code == 200
    updated = response.json()
    assert {key: updated[key] for key in feedback} == feedback
    assert updated["provenance"] == "self_reported"
    assert updated["sets"] == payload["sets"]
    session = TrainingSession.objects.get()
    assert (session.rpe, session.duration_s, session.pain_notes, session.provenance) == (
        8,
        3600,
        "Molestia en el codo.",
        "self_reported",
    )


def test_sending_sets_replaces_them_and_an_invalid_one_keeps_the_previous(
    client, pull_up
):
    payload = post(client, log(pull_up, reps=5), log(pull_up, reps=4)).json()
    url = session_url(payload)

    response = client.patch(url, {"sets": [log(pull_up, reps=-1)]}, format="json")
    assert response.status_code == 400
    assert client.get(url).json() == payload

    response = client.patch(url, {"sets": [log(pull_up, reps=6)]}, format="json")
    assert response.status_code == 200
    assert [s["metrics"] for s in response.json()["sets"]] == [{"reps": 6}]
    assert PerformedSet.objects.count() == 1


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("rpe", 0),
        ("rpe", 11),
        ("duration_s", 0),
        ("duration_s", 86401),
        ("planned_session", 0),
        ("date", (timezone.localdate() + timedelta(days=2)).isoformat()),
    ],
)
def test_rejects_invalid_session_values(client, field, value):
    response = post(client, **{field: value})

    assert response.status_code == 400
    assert set(response.json()) == {field}


def test_sessions_are_isolated_between_athletes(
    athlete, pull_up, assert_owner_isolation
):
    other = get_user_model().objects.create_user(username="other")
    own, foreign = (
        TrainingSession.objects.create(owner=owner, date=date(2026, 12, 20))
        for owner in (athlete, other)
    )
    PerformedSet.objects.create(
        session=foreign, exercise=pull_up, position=1, metrics={"reps": 5}
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=SESSIONS_URL,
        own_url=f"{SESSIONS_URL}/{own.pk}",
        foreign_url=f"{SESSIONS_URL}/{foreign.pk}",
        changes={"date": "2026-12-19", "sets": []},
    )


def test_account_deletion_removes_sessions_and_logged_exercises_are_kept(
    client, pull_up
):
    assert post(client, log(pull_up, reps=5)).status_code == 201
    with pytest.raises(RestrictedError):
        pull_up.delete()

    response = client.post(
        "/api/auth/delete-account", {"password": PASSWORD}, format="json"
    )

    assert response.status_code == 204
    assert not PerformedSet.objects.exists()
    assert Exercise.objects.filter(pk=pull_up.pk).exists()
