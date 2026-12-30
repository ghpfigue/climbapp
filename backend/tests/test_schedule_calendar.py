from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.profile.models import AthleteProfile
from apps.scheduling.free_time import free_time
from apps.scheduling.models import (
    OccasionalActivity,
    RecurringActivity,
    ScheduleConstraint,
    TemporaryModification,
)
from apps.scheduling.occurrences import expand_schedule


OCCURRENCES_URL = "/api/schedule/occurrences"
FREE_TIME_URL = "/api/schedule/free-time"
CORDOBA = "America/Argentina/Cordoba"
MADRID = "Europe/Madrid"
# January 4, 2027 is a Monday.
MONDAY, TUESDAY, SUNDAY = date(2027, 1, 4), date(2027, 1, 5), date(2027, 1, 10)
TWO_WEEKS = {"starts_on": "2027-01-04", "ends_on": "2027-01-17"}
HOUR = 3600

pytestmark = pytest.mark.django_db(transaction=True)


def create_athlete(username, time_zone=CORDOBA):
    user = get_user_model().objects.create_user(
        username=username, password="Athlete passphrase 35!"
    )
    AthleteProfile.objects.update_or_create(
        user=user, defaults={"time_zone": time_zone}
    )
    return user


@pytest.fixture
def athlete():
    return create_athlete("athlete")


@pytest.fixture
def client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


def set_zone(owner, zone):
    AthleteProfile.objects.filter(user=owner).update(time_zone=zone)


def values(changes):
    return {
        "type": "climbing",
        "start_time": time(18),
        "time_zone": CORDOBA,
        "duration_s": 2 * HOUR,
        "flexibility": "fixed",
    } | changes


def rule(owner, weekdays, **changes):
    return RecurringActivity.objects.create(
        owner=owner,
        weekdays=weekdays,
        **({"starts_on": date(2020, 1, 1)} | values(changes)),
    )


def outing(owner, day, **changes):
    return OccasionalActivity.objects.create(owner=owner, date=day, **values(changes))


def constrain(owner, kind, severity="hard", **parameters):
    return ScheduleConstraint.objects.create(
        owner=owner, type=kind, severity=severity, parameters=parameters
    )


def window(owner, start, end, weekdays=(1, 2, 3, 4, 5, 6, 7), **kwargs):
    return constrain(
        owner,
        "time_window",
        weekdays=list(weekdays),
        start_time=start,
        end_time=end,
        **kwargs,
    )


def hours(owner, day):
    return [
        (f"{slot.starts_at:%d %H:%M}", f"{slot.ends_at:%d %H:%M}")
        for slot in free_time(owner, day).slots
    ]


def test_expands_two_weeks_with_exceptions_in_the_athletes_time_zone(client, athlete):
    set_zone(athlete, MADRID)
    climbing = rule(athlete, [2])
    trip = outing(athlete, date(2027, 1, 9), start_time=time(9), is_locked=True)
    TemporaryModification.objects.create(
        owner=athlete,
        recurring_activity=climbing,
        action="change",
        starts_on=TUESDAY,
        ends_on=TUESDAY,
        start_time=time(21),
        duration_s=HOUR,
    )
    cancelled = rule(athlete, [3])
    TemporaryModification.objects.create(
        owner=athlete,
        recurring_activity=cancelled,
        action="cancel",
        starts_on=date(2027, 1, 6),
        ends_on=date(2027, 1, 13),
    )

    response = client.get(OCCURRENCES_URL, TWO_WEEKS)

    assert response.status_code == 200
    payload = response.json()
    assert [
        (item["occurrence"], item["starts_at"], item["ends_at"]) for item in payload
    ] == [
        (
            # The local date of the activity is the previous one.
            reference(climbing, "2027-01-05"),
            "2027-01-06T01:00:00+01:00",
            "2027-01-06T02:00:00+01:00",
        ),
        (
            reference(trip, "2027-01-09"),
            "2027-01-09T13:00:00+01:00",
            "2027-01-09T15:00:00+01:00",
        ),
        (
            reference(climbing, "2027-01-12"),
            "2027-01-12T22:00:00+01:00",
            "2027-01-13T00:00:00+01:00",
        ),
    ]
    assert payload[1] | {"occurrence": None, "starts_at": None, "ends_at": None} == {
        "occurrence": None,
        "type": "climbing",
        "starts_at": None,
        "ends_at": None,
        "duration_s": 7200,
        "location": None,
        "flexibility": "fixed",
        "is_locked": True,
        "is_removable": False,
        "is_replaceable": False,
        "is_reschedulable": False,
        "is_completed": False,
        "start_time_issue": None,
        "overlaps": [],
    }


def reference(activity, day):
    is_rule = isinstance(activity, RecurringActivity)
    return {
        "recurring_activity": activity.pk if is_rule else None,
        "occasional_activity": None if is_rule else activity.pk,
        "date": day,
    }


def test_range_includes_what_reaches_it_from_the_previous_day(athlete):
    rule(athlete, [7], start_time=time(23))
    rule(athlete, [1], start_time=time(22))

    # Sunday's ends on Monday; Monday's ends exactly when Tuesday starts.
    assert [item.local.date for item in expand_schedule(athlete, MONDAY, MONDAY)] == [
        date(2027, 1, 3),
        MONDAY,
    ]
    assert expand_schedule(athlete, TUESDAY, TUESDAY) == []


def test_marks_overlaps_but_not_consecutive_activities(client, athlete):
    climbing = rule(athlete, [2])
    # 18:30 to 19:30 in Cordoba.
    match = outing(
        athlete, TUESDAY, start_time=time(22, 30), time_zone=MADRID, duration_s=HOUR
    )
    outing(athlete, TUESDAY, start_time=time(20))

    payload = client.get(OCCURRENCES_URL, TWO_WEEKS).json()

    assert [item["overlaps"] for item in payload] == [
        [reference(match, "2027-01-05")],
        [reference(climbing, "2027-01-05")],
        [],
        [],
    ]


def test_marks_overlaps_with_occurrences_outside_the_range(athlete):
    rule(athlete, [1], start_time=time(23), duration_s=3 * HOUR)
    late = outing(athlete, TUESDAY, start_time=time(1))

    [item] = expand_schedule(athlete, MONDAY, MONDAY)

    assert [overlap.activity for overlap in item.overlaps] == [late]


def test_resolves_doubtful_start_times_and_flags_them(athlete):
    set_zone(athlete, MADRID)
    # Clocks go forward on March 28, 2027 and back on October 31, 2027.
    forward, back = date(2027, 3, 28), date(2027, 10, 31)
    for day in (forward, back):
        outing(athlete, day, start_time=time(2, 30), time_zone=MADRID)

    [skipped] = expand_schedule(athlete, forward, forward)
    [repeated] = expand_schedule(athlete, back, back)

    assert skipped.start_time_issue == "nonexistent"
    assert skipped.starts_at.isoformat() == "2027-03-28T03:30:00+02:00"
    assert repeated.start_time_issue == "ambiguous"
    assert repeated.starts_at.isoformat() == "2027-10-31T02:30:00+02:00"
    # Two real hours, although the clock only advances one.
    assert repeated.ends_at.isoformat() == "2027-10-31T03:30:00+01:00"


def test_overlaps_compare_instants_when_the_clock_goes_back(athlete):
    set_zone(athlete, MADRID)
    back = date(2027, 10, 31)
    # 02:30 to 02:45 the first time, and 02:15 to 02:45 the second one.
    outing(athlete, back, start_time=time(2, 30), time_zone=MADRID, duration_s=15 * 60)
    outing(athlete, back, start_time=time(1, 15), time_zone="UTC", duration_s=30 * 60)

    assert [item.overlaps for item in expand_schedule(athlete, back, back)] == [(), ()]


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"starts_on": ""}, "starts_on"),
        ({"ends_on": "2027-01-03"}, "ends_on"),
        ({"ends_on": "2027-04-06"}, "ends_on"),
        ({"starts_on": "0001-01-01"}, "starts_on"),
        ({"ends_on": "9999-12-31"}, "ends_on"),
    ],
)
def test_rejects_invalid_ranges(client, changes, field):
    response = client.get(OCCURRENCES_URL, TWO_WEEKS | changes)

    assert response.status_code == 400
    assert set(response.json()) == {field}


def test_range_error_is_shown_in_spanish(client):
    response = client.get(OCCURRENCES_URL, TWO_WEEKS | {"ends_on": "2027-04-06"})

    assert response.json() == {"ends_on": ["El rango no puede superar los 92 días."]}
    accepted = client.get(OCCURRENCES_URL, TWO_WEEKS | {"ends_on": "2027-04-05"})
    assert accepted.status_code == 200


def test_free_time_excludes_activities_and_hours_outside_hard_windows(client, athlete):
    window(athlete, "07:00:00", "09:00:00")
    window(athlete, "17:00:00", "00:00:00", weekdays=[2])
    window(athlete, "10:00:00", "11:00:00", severity="soft")
    rule(athlete, [2], flexibility="flexible")
    outing(athlete, TUESDAY, start_time=time(8, 30), type="rest")

    response = client.get(FREE_TIME_URL, {"date": "2027-01-05"})

    assert response.status_code == 200
    assert response.json() == {
        "date": "2027-01-05",
        "slots": [
            {
                "starts_at": "2027-01-05T07:00:00-03:00",
                "ends_at": "2027-01-05T08:30:00-03:00",
            },
            {
                "starts_at": "2027-01-05T17:00:00-03:00",
                "ends_at": "2027-01-05T18:00:00-03:00",
            },
            {
                "starts_at": "2027-01-05T20:00:00-03:00",
                "ends_at": "2027-01-06T00:00:00-03:00",
            },
        ],
        "remaining_training_s": None,
    }
    assert hours(athlete, MONDAY) == [("04 07:00", "04 09:00")]


def test_a_window_does_not_limit_the_other_days(athlete):
    window(athlete, "18:00:00", "20:00:00", weekdays=[1])

    assert hours(athlete, MONDAY) == [("04 18:00", "04 20:00")]
    assert hours(athlete, TUESDAY) == [("05 00:00", "06 00:00")]


def test_only_hard_rest_days_have_no_free_time(athlete):
    constrain(athlete, "rest_days", weekdays=[7])
    constrain(athlete, "rest_days", severity="soft", weekdays=[1])

    assert hours(athlete, SUNDAY) == []
    assert hours(athlete, MONDAY) == [("04 00:00", "05 00:00")]


def test_reports_the_training_time_left_under_the_strictest_maximum(athlete):
    constrain(athlete, "max_duration", max_daily_s=5 * HOUR // 2, max_weekly_s=5 * HOUR)
    constrain(athlete, "max_duration", severity="soft", max_daily_s=1)
    rule(athlete, [1, 2])
    # Overlapping time counts once, and rest does not count.
    outing(athlete, MONDAY, start_time=time(19), duration_s=HOUR)
    outing(athlete, MONDAY, start_time=time(8), type="rest")

    # Daily maximum: 2.5 h - 2 h.
    assert free_time(athlete, MONDAY).remaining_training_s == HOUR // 2
    # Weekly maximum: 5 h - 4 h.
    assert free_time(athlete, SUNDAY).remaining_training_s == HOUR

    outing(athlete, SUNDAY, start_time=time(23), duration_s=3 * HOUR)

    # Only the hour before midnight belongs to that week.
    wednesday = free_time(athlete, date(2027, 1, 6))
    assert (wednesday.slots, wednesday.remaining_training_s) == ((), 0)


def test_free_time_follows_the_real_length_of_the_day(athlete):
    set_zone(athlete, MADRID)
    back = date(2027, 10, 31)
    # The second 02:00 to 03:00 of the night.
    outing(athlete, back, start_time=time(1), time_zone="UTC", duration_s=HOUR)

    slots = free_time(athlete, back).slots

    assert [
        (slot.starts_at.isoformat(), slot.ends_at.isoformat()) for slot in slots
    ] == [
        ("2027-10-31T00:00:00+02:00", "2027-10-31T02:00:00+01:00"),
        ("2027-10-31T03:00:00+01:00", "2027-11-01T00:00:00+01:00"),
    ]


def test_free_time_requires_a_valid_date(client):
    for query in ({}, {"date": "2027-02-30"}, {"date": "9999-12-31"}):
        response = client.get(FREE_TIME_URL, query)
        assert response.status_code == 400
        assert set(response.json()) == {"date"}


def test_the_calendar_is_private(client):
    other = create_athlete("other")
    rule(other, [1])
    constrain(other, "rest_days", weekdays=[1])

    assert client.get(OCCURRENCES_URL, TWO_WEEKS).json() == []
    [slot] = client.get(FREE_TIME_URL, {"date": "2027-01-04"}).json()["slots"]
    assert datetime.fromisoformat(slot["ends_at"]) == datetime(
        2027, 1, 5, tzinfo=ZoneInfo(CORDOBA)
    )
    for url in (OCCURRENCES_URL, FREE_TIME_URL):
        assert APIClient().get(url).status_code in (401, 403)
