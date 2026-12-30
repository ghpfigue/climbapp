from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model

from apps.profile.models import AthleteProfile
from apps.resources.models import (
    AvailabilityException,
    AvailabilityWindow,
    EquipmentItem,
    EquipmentType,
    Location,
)
from apps.resources.services import available_resources


UTC = ZoneInfo("UTC")
CORDOBA = ZoneInfo("America/Argentina/Cordoba")  # UTC-3 all year.
MADRID = ZoneInfo("Europe/Madrid")
MONDAY = date(2027, 1, 4)
TUESDAY = date(2027, 1, 5)
pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete():
    user = get_user_model().objects.create_user(username="athlete", password="Athlete passphrase 35!")
    AthleteProfile.objects.create(user=user, time_zone=CORDOBA.key)
    return user


@pytest.fixture
def gym(athlete):
    return create_location(athlete)


@pytest.fixture
def hangboard(gym):
    return create_item(gym)


def create_location(owner, **fields):
    return Location.objects.create(owner=owner, name="Rocódromo", type=Location.Type.CLIMBING_GYM, **fields)


def create_item(location, slug="hangboard"):
    equipment_type = EquipmentType.objects.get(slug=slug)
    assert equipment_type.current_schema is not None
    return EquipmentItem.objects.create(
        owner=location.owner,
        location=location,
        equipment_type=equipment_type,
        schema_version=equipment_type.current_schema,
    )


def resource_field(resource):
    return {"location" if isinstance(resource, Location) else "equipment_item": resource}


def add_window(resource, starts_at=time(8), ends_at=time(22), weekdays=(1,), **fields):
    return AvailabilityWindow.objects.create(
        owner=resource.owner,
        weekdays=list(weekdays),
        starts_at=starts_at,
        ends_at=ends_at,
        **resource_field(resource),
        **fields,
    )


def add_exception(resource, starts_on, ends_on):
    return AvailabilityException.objects.create(
        owner=resource.owner, starts_on=starts_on, ends_on=ends_on, **resource_field(resource)
    )


def at(day, hour=12, minute=0, second=0, microsecond=0, zone=CORDOBA):
    return datetime.combine(day, time(hour, minute, second, microsecond), tzinfo=zone)


def is_open(location, moment):
    return available_resources(location, moment).is_available


def test_returns_the_equipment_of_a_location_without_restrictions(gym, hangboard):
    create_item(create_location(gym.owner))

    resources = available_resources(gym, at(MONDAY))

    assert resources.location == gym
    assert resources.is_available
    assert resources.equipment_items == (hangboard,)


def test_returns_only_the_equipment_available_by_its_own_windows_and_exceptions(gym, hangboard):
    add_window(gym)
    in_hours, out_of_hours, lent = (create_item(gym) for _ in range(3))
    add_window(in_hours, time(10), time(13))
    add_window(out_of_hours, time(18), time(20))
    add_window(lent, time(10), time(13))
    add_exception(lent, MONDAY, MONDAY)

    assert available_resources(gym, at(MONDAY)).equipment_items == (hangboard, in_hours)


def test_outside_its_windows_the_location_is_unavailable_and_offers_no_equipment(gym, hangboard):
    add_window(gym)
    add_window(hangboard, weekdays=range(1, 8))

    resources = available_resources(gym, at(TUESDAY))

    assert not resources.is_available
    assert resources.equipment_items == ()


def test_an_exception_of_the_location_wins_over_the_windows(gym, hangboard):
    add_window(gym, weekdays=range(1, 8))
    add_exception(gym, MONDAY, TUESDAY)

    assert is_open(gym, at(MONDAY - timedelta(days=1), 21, 59))
    assert not is_open(gym, at(MONDAY, 8))
    assert not is_open(gym, at(TUESDAY, 21, 59))
    assert is_open(gym, at(TUESDAY + timedelta(days=1), 8))
    assert available_resources(gym, at(MONDAY)).equipment_items == ()


def test_an_exception_covers_the_whole_local_day(gym):
    add_exception(gym, MONDAY, MONDAY)

    # Monday in Córdoba goes from 03:00 UTC on Monday to 03:00 UTC on Tuesday.
    assert is_open(gym, at(MONDAY, 2, 59, 59, zone=UTC))
    assert not is_open(gym, at(MONDAY, 3, zone=UTC))
    assert not is_open(gym, at(TUESDAY, 2, 59, 59, zone=UTC))
    assert is_open(gym, at(TUESDAY, 3, zone=UTC))


def test_an_archived_location_is_unavailable(gym, hangboard):
    gym.archive()

    resources = available_resources(gym, at(MONDAY))

    assert not resources.is_available
    assert resources.equipment_items == ()


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (at(MONDAY, 7, 59, 59, 999999), False),
        (at(MONDAY, 8), True),
        (at(MONDAY, 21, 59, 59, 999999), True),
        (at(MONDAY, 22), False),
    ],
)
def test_a_window_includes_its_start_and_excludes_its_end(gym, moment, expected):
    add_window(gym)

    assert is_open(gym, moment) is expected


def test_a_window_that_ends_at_midnight_lasts_until_the_day_changes(gym):
    add_window(gym, time(20), time(0))

    assert is_open(gym, at(MONDAY, 23, 59, 59, 999999))
    assert not is_open(gym, at(TUESDAY, 0))
    assert not is_open(gym, at(MONDAY, 0))


def test_two_windows_cover_a_night_across_midnight(gym):
    add_window(gym, time(20), time(0), weekdays=[1])
    add_window(gym, time(0), time(2), weekdays=[2])

    assert is_open(gym, at(MONDAY, 23, 59, 59, 999999))
    assert is_open(gym, at(TUESDAY, 0))
    assert not is_open(gym, at(TUESDAY, 2))


def test_validity_dates_are_both_included(gym):
    next_monday = MONDAY + timedelta(weeks=1)
    add_window(gym, valid_from=MONDAY, valid_until=next_monday)

    assert not is_open(gym, at(MONDAY - timedelta(weeks=1)))
    assert is_open(gym, at(MONDAY))
    assert is_open(gym, at(next_monday))
    assert not is_open(gym, at(next_monday + timedelta(weeks=1)))


def test_the_weekday_is_the_local_one_when_the_utc_date_differs(gym):
    add_window(gym, time(20), time(0))

    # 01:00 UTC on Tuesday is 22:00 on Monday in Córdoba.
    assert is_open(gym, at(TUESDAY, 1, zone=UTC))
    assert not is_open(gym, at(MONDAY, 22, zone=UTC))


def test_the_same_instant_depends_on_the_time_zone_of_the_owner(gym):
    add_window(gym)
    moment = at(MONDAY, 21, 30, zone=UTC)
    assert is_open(gym, moment)

    AthleteProfile.objects.filter(user=gym.owner).update(time_zone=MADRID.key)

    assert not is_open(gym, moment)


def test_an_owner_without_a_profile_uses_the_default_time_zone(gym):
    AthleteProfile.objects.filter(user=gym.owner).delete()
    add_window(gym)

    assert is_open(gym, at(MONDAY, 8))
    assert not is_open(gym, at(MONDAY, 8, zone=UTC))


def test_opening_hours_follow_daylight_saving_time(gym):
    AthleteProfile.objects.filter(user=gym.owner).update(time_zone=MADRID.key)
    add_window(gym, weekdays=range(1, 8))

    # Madrid moves from UTC+1 to UTC+2 on 2027-03-28.
    assert not is_open(gym, at(date(2027, 3, 27), 6, zone=UTC))
    assert is_open(gym, at(date(2027, 3, 27), 7, zone=UTC))
    assert is_open(gym, at(date(2027, 3, 28), 6, zone=UTC))
    assert not is_open(gym, at(date(2027, 3, 28), 20, zone=UTC))


def test_rejects_a_moment_without_time_zone(gym):
    with pytest.raises(ValueError, match="time zone"):
        available_resources(gym, datetime(2027, 1, 4, 12))


def test_the_number_of_queries_does_not_depend_on_the_equipment(gym, hangboard, django_assert_num_queries):
    for _ in range(3):
        add_window(create_item(gym))
    location = Location.objects.select_related("owner").get(pk=gym.pk)

    # Time zone, rules of the location (2), equipment and its rules (2).
    with django_assert_num_queries(6):
        items = available_resources(location, at(MONDAY)).equipment_items
        assert [item.equipment_type.slug for item in items] == ["hangboard"] * 4
