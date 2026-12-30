from concurrent.futures import ThreadPoolExecutor
from datetime import date, time
from time import monotonic, sleep

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from rest_framework.test import APIClient

from apps.resources.models import (
    AvailabilityException,
    AvailabilityWindow,
    EquipmentItem,
    EquipmentType,
    Location,
)


WINDOWS_URL = "/api/availability-windows"
EXCEPTIONS_URL = "/api/availability-exceptions"
PASSWORD = "Athlete passphrase 35!"
WORKDAYS = [1, 2, 3, 4, 5]
pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(username="athlete", password=PASSWORD)


@pytest.fixture
def other():
    return get_user_model().objects.create_user(username="other", password=PASSWORD)


@pytest.fixture
def athlete_client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


@pytest.fixture
def gym(athlete):
    return create_location(athlete)


@pytest.fixture
def hangboard(gym):
    return create_hangboard(gym)


def create_location(owner, **fields):
    return Location.objects.create(owner=owner, name="Rocódromo", type=Location.Type.CLIMBING_GYM, **fields)


def create_hangboard(location):
    equipment_type = EquipmentType.objects.get(slug="hangboard")
    assert equipment_type.current_schema is not None
    return EquipmentItem.objects.create(
        owner=location.owner,
        location=location,
        equipment_type=equipment_type,
        schema_version=equipment_type.current_schema,
        properties={"hold_depths": [0.02]},
    )


def hours(starts_at="08:00", ends_at="22:00", weekdays=WORKDAYS, **fields):
    return {"weekdays": weekdays, "starts_at": starts_at, "ends_at": ends_at, **fields}


def create_window(location, **fields):
    return AvailabilityWindow.objects.create(owner=location.owner, location=location, **hours(**fields))


def create_exception(owner, starts_on="2027-01-01", ends_on="2027-01-15", **resource):
    return AvailabilityException.objects.create(owner=owner, starts_on=starts_on, ends_on=ends_on, **resource)


def window_url(window):
    return f"{WINDOWS_URL}/{window.pk}"


@pytest.mark.parametrize("url", [WINDOWS_URL, EXCEPTIONS_URL])
def test_requires_authentication(url):
    assert APIClient().get(url).status_code == 401


def test_saves_a_weekly_window_for_a_location(athlete, athlete_client, gym):
    response = athlete_client.post(
        WINDOWS_URL, {"location": gym.pk, **hours(weekdays=[5, 1, 2, 3, 4, 1])}, format="json"
    )

    assert response.status_code == 201, response.json()
    window = gym.availabilitywindows.get()
    assert (window.owner, window.equipment_item) == (athlete, None)
    assert window.weekdays == WORKDAYS
    assert (window.starts_at, window.ends_at) == (time(8), time(22))
    assert (window.valid_from, window.valid_until) == (None, None)


def test_saves_an_exception_for_a_piece_of_equipment(athlete, athlete_client, hangboard):
    data = {"equipment_item": hangboard.pk, "starts_on": "2027-01-01", "ends_on": "2027-01-15", "reason": "Prestado"}

    response = athlete_client.post(EXCEPTIONS_URL, data, format="json")

    assert response.status_code == 201, response.json()
    exception = hangboard.availabilityexceptions.get()
    assert (exception.owner, exception.location) == (athlete, None)
    assert (exception.starts_on, exception.ends_on) == (date(2027, 1, 1), date(2027, 1, 15))
    assert exception.reason == "Prestado"


def test_reports_the_windows_that_conflict(athlete_client, gym):
    window = create_window(gym)
    create_window(gym, weekdays=[6])

    response = athlete_client.post(
        WINDOWS_URL, {"location": gym.pk, **hours("10:00", "23:00", [5, 7])}, format="json"
    )

    assert response.status_code == 409
    assert response.json()["code"] == "availability_window_overlap"
    assert [conflict["id"] for conflict in response.json()["conflicts"]] == [window.pk]
    assert gym.availabilitywindows.count() == 2


@pytest.mark.parametrize(
    ("stored", "submitted", "conflict"),
    [
        (hours(), hours(), True),
        (hours("08:00", "12:00"), hours("12:00", "22:00"), False),
        (hours("08:00", "12:01"), hours("12:00", "22:00"), True),
        (hours("20:00", "00:00"), hours("23:00", "23:30"), True),
        (hours("23:00", "23:30"), hours("00:00", "00:00"), True),
        (hours("20:00", "00:00"), hours("08:00", "20:00"), False),
        (hours(), hours(weekdays=[6, 7]), False),
        # Periods that share no dates, one date, and only dates without a common weekday.
        (hours(valid_until="2027-01-31"), hours(valid_from="2027-02-01"), False),
        (hours(valid_until="2027-02-01"), hours(valid_from="2027-02-01"), True),
        (hours(weekdays=[1, 5], valid_until="2027-02-02"), hours(weekdays=[5], valid_from="2027-02-01"), False),
        (hours(), hours("09:00", "14:00", valid_from="2027-02-01", valid_until="2027-02-28"), True),
    ],
)
def test_detects_overlaps(athlete_client, gym, stored, submitted, conflict):
    create_window(gym, **stored)

    response = athlete_client.post(WINDOWS_URL, {"location": gym.pk, **submitted}, format="json")

    assert response.status_code == (409 if conflict else 201), response.json()


def test_each_resource_has_its_own_windows(athlete, athlete_client, gym, hangboard):
    create_window(gym)

    for resource in ({"location": create_location(athlete).pk}, {"equipment_item": hangboard.pk}):
        assert athlete_client.post(WINDOWS_URL, {**resource, **hours()}, format="json").status_code == 201
    response = athlete_client.post(WINDOWS_URL, {"equipment_item": hangboard.pk, **hours()}, format="json")
    assert response.status_code == 409


def test_updating_a_window_checks_the_others(athlete_client, gym):
    morning = create_window(gym, starts_at="08:00", ends_at="12:00")
    afternoon = create_window(gym, starts_at="14:00", ends_at="22:00")

    assert athlete_client.patch(window_url(morning), {"ends_at": "13:00"}, format="json").status_code == 200
    response = athlete_client.patch(window_url(morning), {"ends_at": "15:00"}, format="json")

    assert response.status_code == 409
    assert [conflict["id"] for conflict in response.json()["conflicts"]] == [afternoon.pk]
    morning.refresh_from_db()
    assert morning.ends_at == time(13)


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"weekdays": []}, "weekdays"),
        ({"weekdays": [0]}, "weekdays"),
        ({"weekdays": [8]}, "weekdays"),
        ({"ends_at": "08:00"}, "ends_at"),
        ({"ends_at": "02:00"}, "ends_at"),
        ({"valid_from": "2027-02-01", "valid_until": "2027-01-31"}, "valid_until"),
        ({"location": None}, "non_field_errors"),
    ],
)
def test_rejects_invalid_windows(athlete_client, gym, changes, field):
    response = athlete_client.post(WINDOWS_URL, {"location": gym.pk, **hours(), **changes}, format="json")
    assert response.status_code == 400
    assert set(response.json()) == {field}

    window = create_window(gym)
    response = athlete_client.patch(window_url(window), changes, format="json")
    assert response.status_code == 400
    assert set(response.json()) == {field}


def test_rejects_an_exception_that_ends_before_it_starts(athlete_client, gym):
    data = {"location": gym.pk, "starts_on": "2027-01-15", "ends_on": "2027-01-14"}

    response = athlete_client.post(EXCEPTIONS_URL, data, format="json")

    assert response.status_code == 400
    assert set(response.json()) == {"ends_on"}

    exception = create_exception(gym.owner, location=gym)
    response = athlete_client.patch(f"{EXCEPTIONS_URL}/{exception.pk}", {"ends_on": "2026-12-31"}, format="json")

    assert response.status_code == 400
    assert set(response.json()) == {"ends_on"}
    exception.refresh_from_db()
    assert exception.ends_on == date(2027, 1, 15)


@pytest.mark.parametrize(
    ("changes", "constraint"),
    [
        ({"location": None}, "availabilitywindow_single_resource"),
        ({"weekdays": []}, "availability_window_weekdays"),
        ({"weekdays": [8]}, "availability_window_weekdays"),
        ({"ends_at": "08:00"}, "availability_window_hours_order"),
        ({"valid_from": "2027-02-01", "valid_until": "2027-01-31"}, "availability_window_validity_order"),
    ],
)
def test_the_database_rejects_invalid_windows(athlete, gym, changes, constraint):
    with pytest.raises(IntegrityError, match=constraint), transaction.atomic():
        AvailabilityWindow.objects.create(owner=athlete, **{"location": gym, **hours(), **changes})


def test_the_database_rejects_invalid_exceptions(athlete, gym, hangboard):
    with pytest.raises(IntegrityError, match="availabilityexception_single_resource"), transaction.atomic():
        create_exception(athlete, location=gym, equipment_item=hangboard)
    with pytest.raises(IntegrityError, match="availability_exception_dates_order"), transaction.atomic():
        create_exception(athlete, location=gym, ends_on="2026-12-31")


# Serialized rollback restores the catalog that the migrations load and the flush removes.
@pytest.mark.django_db(transaction=True, serialized_rollback=True)
def test_a_concurrent_request_sees_the_window_saved_before_it(athlete_client, gym):
    def post():
        try:
            return athlete_client.post(WINDOWS_URL, {"location": gym.pk, **hours()}, format="json")
        finally:
            connection.close()

    def requests_waiting():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))"
            )
            return cursor.fetchone()[0]

    with ThreadPoolExecutor(max_workers=1) as executor:
        with transaction.atomic():
            Location.objects.select_for_update().get(pk=gym.pk)
            request = executor.submit(post)
            deadline = monotonic() + 10
            while not requests_waiting():
                assert monotonic() < deadline, "The request did not wait for the lock."
                sleep(0.02)
            window = create_window(gym)
        response = request.result(timeout=10)

    assert response.status_code == 409
    assert [conflict["id"] for conflict in response.json()["conflicts"]] == [window.pk]
    assert gym.availabilitywindows.count() == 1


@pytest.mark.parametrize(
    ("url", "data"),
    [(WINDOWS_URL, hours()), (EXCEPTIONS_URL, {"starts_on": "2027-01-01", "ends_on": "2027-01-01"})],
)
def test_rejects_resources_that_cannot_be_used(athlete, other, athlete_client, gym, hangboard, url, data):
    foreign = create_location(other)
    archived = create_location(athlete, is_archived=True)

    for resource, field in [
        ({"location": foreign.pk}, "location"),
        ({"location": archived.pk}, "location"),
        ({"equipment_item": create_hangboard(foreign).pk}, "equipment_item"),
        ({"equipment_item": create_hangboard(archived).pk}, "equipment_item"),
        ({"location": gym.pk, "equipment_item": hangboard.pk}, "non_field_errors"),
    ]:
        response = athlete_client.post(url, {**data, **resource}, format="json")
        assert response.status_code == 400
        assert set(response.json()) == {field}


def test_lists_the_entries_of_a_resource(athlete_client, gym, hangboard):
    window = create_window(gym)
    hangboard_window = AvailabilityWindow.objects.create(owner=gym.owner, equipment_item=hangboard, **hours())

    def listed(**filters):
        response = athlete_client.get(WINDOWS_URL, filters)
        assert response.status_code == 200
        return [entry["id"] for entry in response.json()]

    assert listed() == [window.pk, hangboard_window.pk]
    assert listed(location=gym.pk) == [window.pk]
    assert listed(equipment_item=hangboard.pk) == [hangboard_window.pk]
    assert athlete_client.get(WINDOWS_URL, {"location": "casa"}).status_code == 400


def test_lists_the_exceptions_of_a_resource(athlete, athlete_client, gym, hangboard):
    closed = create_exception(athlete, location=gym)
    lent = create_exception(athlete, equipment_item=hangboard)

    for filters, expected in [
        ({}, [closed.pk, lent.pk]),
        ({"location": gym.pk}, [closed.pk]),
        ({"equipment_item": hangboard.pk}, [lent.pk]),
    ]:
        response = athlete_client.get(EXCEPTIONS_URL, filters)
        assert response.status_code == 200
        assert [entry["id"] for entry in response.json()] == expected


def test_entries_are_isolated_between_athletes(athlete, other, gym, assert_owner_isolation):
    foreign_gym = create_location(other)
    windows = [create_window(location) for location in (gym, foreign_gym)]
    exceptions = [
        AvailabilityException.objects.create(
            owner=location.owner, location=location, starts_on="2027-01-01", ends_on="2027-01-15"
        )
        for location in (gym, foreign_gym)
    ]

    for url, (own, foreign), changes in [
        (WINDOWS_URL, windows, {"ends_at": "23:00"}),
        (EXCEPTIONS_URL, exceptions, {"reason": "Feriado"}),
    ]:
        assert_owner_isolation(
            own=own,
            foreign=foreign,
            list_url=url,
            own_url=f"{url}/{own.pk}",
            foreign_url=f"{url}/{foreign.pk}",
            changes=changes,
        )


def test_deleting_a_resource_removes_its_availability(athlete_client, gym, hangboard):
    window = create_window(gym)
    AvailabilityException.objects.create(
        owner=gym.owner, equipment_item=hangboard, starts_on="2027-01-01", ends_on="2027-01-15"
    )

    # The equipment archives the location, which keeps its windows.
    assert athlete_client.delete(f"/api/locations/{gym.pk}").status_code == 204
    assert AvailabilityWindow.objects.filter(pk=window.pk).exists()

    assert athlete_client.delete(f"/api/equipment-items/{hangboard.pk}").status_code == 204
    assert not AvailabilityException.objects.exists()
    assert athlete_client.delete(f"/api/locations/{gym.pk}").status_code == 204
    assert not AvailabilityWindow.objects.exists()


def test_deleting_the_account_removes_its_availability(athlete, gym, hangboard):
    create_window(gym)
    AvailabilityWindow.objects.create(owner=athlete, equipment_item=hangboard, **hours())

    athlete.delete()

    assert not AvailabilityWindow.objects.exists()
