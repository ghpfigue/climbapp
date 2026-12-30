from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.exercises.models import Exercise, ExerciseParameter
from apps.resources.models import Location
from apps.training.models import PlannedSession, PrescribedExercise, TrainingPlan


Code = ExerciseParameter.Code
UNSUPPORTED = "This exercise does not support this parameter."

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
    return TrainingPlan.objects.create(
        owner=athlete, name="Temporada", starts_on="2027-01-04", ends_on="2027-06-27"
    )


@pytest.fixture
def location(athlete):
    return Location.objects.create(owner=athlete, name="Casa", type="home")


@pytest.fixture
def session(plan, location):
    return PlannedSession.objects.create(
        plan=plan,
        date="2027-01-05",
        location=location,
        name="Fuerza",
        estimated_duration_s=3600,
    )


def make_exercise(name, **parameters):
    exercise = Exercise.objects.create(
        name_es=name,
        description_es=name,
        objectives=["Entrenar."],
        primary_capacities=[Exercise.Capacity.STRENGTH],
        movement_patterns=[Exercise.MovementPattern.PULL],
        minimum_experience=Exercise.Experience.BEGINNER,
        intensity=Exercise.Intensity.HIGH,
    )
    for code, attrs in parameters.items():
        ExerciseParameter.objects.create(exercise=exercise, code=code, **attrs)
    return exercise


@pytest.fixture
def pull_up():
    return make_exercise(
        "Dominadas",
        sets={"required": True},
        reps={"max_value": Decimal(30)},
        load={"max_value": Decimal(40)},
        rest={},
        grip={"allowed_values": ["pronated", "neutral"]},
        tempo={},
    )


@pytest.fixture
def stretch():
    return make_exercise("Estiramiento", duration={"required": True})


def sessions_url(plan):
    return f"/api/training/plans/{plan.pk}/sessions"


def session_url(session):
    return f"{sessions_url(session.plan)}/{session.pk}"


def prescriptions_url(session):
    return f"{session_url(session)}/prescriptions"


def prescribe(client, session, exercise, parameters, **data):
    return client.post(
        prescriptions_url(session),
        {"exercise": exercise.pk, "parameters": parameters, **data},
        format="json",
    )


def arrangement(client, session):
    items = client.get(session_url(session)).json()["prescriptions"]
    return [(item["block"], item["position"], item["id"]) for item in items]


@pytest.fixture
def items(session, pull_up):
    """Two exercises in the warm-up and three in the main block."""
    return [
        PrescribedExercise.objects.create(
            session=session,
            exercise=pull_up,
            block=block,
            position=position,
            parameters={"sets": 3},
        ).pk
        for block, position in [
            ("warm_up", 1),
            ("warm_up", 2),
            ("main", 1),
            ("main", 2),
            ("main", 3),
        ]
    ]


def test_plans_a_session(client, plan, location):
    data = {
        "date": "2027-01-04",
        "location": location.pk,
        "name": "Fuerza",
        "estimated_duration_s": 5400,
    }
    response = client.post(sessions_url(plan), data, format="json")
    assert response.status_code == 201
    assert response.json().items() >= (data | {"plan": plan.pk, "prescriptions": []}).items()
    assert [item["id"] for item in client.get(sessions_url(plan)).json()] == [
        response.json()["id"]
    ]


@pytest.mark.parametrize("field", ["date", "location", "estimated_duration_s"])
def test_session_requires_date_location_and_duration(client, plan, location, field):
    data = {
        "date": "2027-01-04",
        "location": location.pk,
        "name": "Fuerza",
        "estimated_duration_s": 5400,
    }
    del data[field]
    response = client.post(sessions_url(plan), data, format="json")
    assert response.status_code == 400
    assert list(response.json()) == [field]


@pytest.mark.parametrize(
    "changes",
    [
        {"date": "2027-01-03"},
        {"date": "2027-06-28"},
        {"estimated_duration_s": 0},
        {"estimated_duration_s": 86401},
    ],
)
def test_rejects_invalid_session_values(client, session, changes):
    response = client.patch(session_url(session), changes, format="json")
    assert response.status_code == 400
    assert list(response.json()) == list(changes)


def test_session_location_must_belong_to_the_athlete(client, session, other):
    foreign = Location.objects.create(owner=other, name="Muro", type="gym")
    response = client.patch(
        session_url(session), {"location": foreign.pk}, format="json"
    )
    assert response.status_code == 400
    assert "location" in response.json()


def test_shrinking_a_plan_cannot_leave_sessions_out(client, plan, session):
    url = f"/api/training/plans/{plan.pk}"
    response = client.patch(
        url,
        {"starts_on": "2027-01-06"},
        format="json",
        headers={"accept-language": "es"},
    )
    assert response.status_code == 400
    assert response.json() == {
        "starts_on": ["Estas fechas dejan afuera sesiones planificadas."]
    }
    assert client.patch(url, {"ends_on": "2027-01-05"}, format="json").status_code == 200


def test_stores_parameters_in_their_canonical_unit(client, session, pull_up):
    response = prescribe(
        client,
        session,
        pull_up,
        {
            "sets": 4,
            "reps": 8,
            "rest": {"value": 1.5, "unit": "min"},
            "grip": "neutral",
            "tempo": "3-1-1-0",
            "load": None,
        },
    )
    assert response.status_code == 201
    expected = {
        "sets": 4,
        "reps": {"value": 8, "unit": "reps"},
        "rest": {"value": 90, "unit": "s"},
        "grip": "neutral",
        "tempo": "3-1-1-0",
    }
    assert response.json()["parameters"] == expected
    assert PrescribedExercise.objects.get().parameters == expected


@pytest.mark.parametrize(
    ("parameters", "field"),
    [
        ({"sets": 3, "edge": 20}, "edge"),
        ({"sets": 3, "reps": 31}, "reps"),
        ({"sets": 3, "reps": {"value": 5, "unit": "kg"}}, "reps"),
        ({"sets": 3, "reps": {"value": 5, "unit": "%"}}, "reps"),
        ({"sets": 3, "grip": "supinated"}, "grip"),
        ({"sets": 1.5}, "sets"),
        ({"sets": 3, "rest": {"value": "1e999999999", "unit": "min"}}, "rest"),
        ({"reps": 5}, "sets"),
        ({"sets": None}, "sets"),
    ],
)
def test_validates_parameters_against_the_exercise(
    client, session, pull_up, parameters, field
):
    response = prescribe(client, session, pull_up, parameters)
    assert response.status_code == 400
    assert list(response.json()["parameters"]) == [field]
    assert not PrescribedExercise.objects.exists()


@pytest.mark.parametrize("parameters", [None, [], "sets", 3])
def test_parameters_must_be_an_object(client, session, pull_up, parameters):
    response = prescribe(client, session, pull_up, parameters)
    assert response.status_code == 400
    assert list(response.json()) == ["parameters"]


@pytest.mark.parametrize(
    ("load", "stored"),
    [
        (20, {"value": 20, "unit": "kg"}),
        ({"value": 12.5, "unit": "kg"}, {"value": 12.5, "unit": "kg"}),
        ({"value": 10, "unit": "lb"}, {"value": 4.535924, "unit": "kg"}),
        # Above the 40 kg of the exercise, which do not limit percentages.
        ({"value": 82.5, "unit": "%"}, {"value": 82.5, "unit": "%"}),
    ],
)
def test_stores_the_load_with_its_unit(client, session, pull_up, load, stored):
    response = prescribe(client, session, pull_up, {"sets": 3, "load": load})
    assert response.status_code == 201
    assert response.json()["parameters"]["load"] == stored
    assert PrescribedExercise.objects.get().parameters["load"] == stored


@pytest.mark.parametrize(
    "load",
    [
        41,
        {"value": 41, "unit": "kg"},
        {"value": 0, "unit": "%"},
        {"value": 201, "unit": "%"},
        {"value": True, "unit": "%"},
        {"unit": "%"},
        {"value": 10, "unit": "s"},
        {"value": 10},
    ],
)
def test_rejects_invalid_loads(client, session, pull_up, load):
    response = prescribe(client, session, pull_up, {"sets": 3, "load": load})
    assert response.status_code == 400
    assert list(response.json()["parameters"]) == ["load"]


def test_relative_load_needs_an_exercise_with_load(client, session, stretch):
    response = prescribe(
        client, session, stretch, {"duration": 30, "load": {"value": 80, "unit": "%"}}
    )
    assert response.status_code == 400
    assert response.json() == {"parameters": {"load": [UNSUPPORTED]}}


def test_changing_the_exercise_checks_the_kept_parameters(
    client, session, pull_up, stretch
):
    pk = prescribe(client, session, pull_up, {"sets": 3}).json()["id"]
    url = f"{prescriptions_url(session)}/{pk}"
    response = client.patch(url, {"exercise": stretch.pk}, format="json")
    assert response.status_code == 400
    assert set(response.json()["parameters"]) == {"sets", "duration"}

    changes = {"exercise": stretch.pk, "parameters": {"duration": 30}}
    response = client.patch(url, changes, format="json")
    assert response.status_code == 200
    assert response.json()["parameters"] == {"duration": {"value": 30, "unit": "s"}}


def test_new_exercises_go_last_in_their_block(client, session, pull_up):
    ids = [
        prescribe(client, session, pull_up, {"sets": 3}, block=block).json()["id"]
        for block in ("cool_down", "main", "warm_up", "main")
    ]
    assert arrangement(client, session) == [
        ("warm_up", 1, ids[2]),
        ("main", 1, ids[1]),
        ("main", 2, ids[3]),
        ("cool_down", 1, ids[0]),
    ]


def test_reorders_exercises_within_and_across_blocks(client, session, items):
    a, b, c, d, e = items
    response = client.put(
        f"{prescriptions_url(session)}/order",
        {"warm_up": [b], "main": [e, a, c], "cool_down": [d]},
        format="json",
    )
    assert response.status_code == 200
    expected = [
        ("warm_up", 1, b),
        ("main", 1, e),
        ("main", 2, a),
        ("main", 3, c),
        ("cool_down", 1, d),
    ]
    assert [
        (item["block"], item["position"], item["id"]) for item in response.json()
    ] == expected
    assert arrangement(client, session) == expected


def test_an_order_must_have_every_exercise_once(client, session, items):
    a, b, c, d, e = items
    before = arrangement(client, session)
    url = f"{prescriptions_url(session)}/order"
    for main in ([c, d], [c, d, e, e], [c, d, e, 999999]):
        data = {"warm_up": [a, b], "main": main, "cool_down": []}
        assert client.put(url, data, format="json").status_code == 400
    assert client.put(url, {"main": items}, format="json").status_code == 400
    assert arrangement(client, session) == before


def test_moving_and_deleting_exercises_leaves_no_gaps(client, session, items):
    a, b, c, d, e = items
    url = prescriptions_url(session)
    response = client.patch(f"{url}/{c}", {"block": "warm_up"}, format="json")
    assert response.status_code == 200
    assert (response.json()["block"], response.json()["position"]) == ("warm_up", 3)
    assert client.delete(f"{url}/{a}").status_code == 204
    assert arrangement(client, session) == [
        ("warm_up", 1, b),
        ("warm_up", 2, c),
        ("main", 1, d),
        ("main", 2, e),
    ]


def test_sessions_are_isolated_between_athletes(session, items, other, plan):
    client = APIClient()
    client.force_login(other)
    own_plan = TrainingPlan.objects.create(
        owner=other, name="Otro", starts_on="2027-01-04", ends_on="2027-06-27"
    )
    through_own_plan = f"{sessions_url(own_plan)}/{session.pk}"
    for base in (session_url(session), through_own_plan):
        assert client.get(base).status_code == 404
        assert client.patch(base, {"name": "x"}, format="json").status_code == 404
        assert client.delete(base).status_code == 404
        assert client.get(f"{base}/prescriptions").status_code == 404
        assert client.post(f"{base}/prescriptions", {}).status_code == 404
        assert client.delete(f"{base}/prescriptions/{items[0]}").status_code == 404
        assert client.put(f"{base}/prescriptions/order", {}).status_code == 404
    assert client.get(sessions_url(plan)).status_code == 404
    assert PrescribedExercise.objects.count() == len(items)


def test_deleting_a_location_in_use_archives_it(session, location):
    location.delete()
    location.refresh_from_db()
    assert location.is_archived


def test_deleting_the_account_deletes_its_sessions(athlete, session, items):
    athlete.delete()
    assert not PlannedSession.objects.exists()
