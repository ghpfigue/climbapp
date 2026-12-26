from datetime import date
from ipaddress import IPv6Address
from uuid import uuid4

import pytest
from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import Client
from django.utils import timezone
from redis.exceptions import ConnectionError

from apps.identity.models import OwnedModel


PASSWORD = "Athlete passphrase 35!"
FROZEN_TODAY = date(2026, 12, 11)

pytestmark = pytest.mark.django_db


@pytest.fixture
def browser():
    return Client(enforce_csrf_checks=True, REMOTE_ADDR=str(IPv6Address(uuid4().int)))


@pytest.fixture
def athlete(monkeypatch):
    monkeypatch.setattr("apps.identity.management.commands.create_athlete.timezone.localdate", lambda: FROZEN_TODAY)
    monkeypatch.setattr("apps.identity.management.commands.create_athlete.getpass", lambda _: PASSWORD)
    call_command("create_athlete", "athlete", date_of_birth="2008-12-11")
    return get_user_model().objects.get(username="athlete")


def csrf_token(browser):
    response = browser.get("/api/auth/csrf", secure=True)
    assert response.status_code == 200
    return response.json()["csrf_token"]


def login(browser, token, *, username="athlete", password=PASSWORD):
    return browser.post(
        "/api/auth/login",
        {"username": username, "password": password},
        content_type="application/json",
        secure=True,
        headers={"X-CSRFToken": token, "Origin": "https://testserver"},
    )


@pytest.mark.parametrize(
    ("birth_date", "message"),
    [
        ("2008-12-12", "Athletes must be at least 18 years old"),
        ("2026-12-12", "Date of birth cannot be in the future"),
        ("2008-02-30", "Enter a valid date of birth"),
    ],
)
def test_create_athlete_rejects_invalid_birth_dates(monkeypatch, birth_date, message):
    monkeypatch.setattr("apps.identity.management.commands.create_athlete.timezone.localdate", lambda: FROZEN_TODAY)
    with pytest.raises(CommandError, match=message):
        call_command("create_athlete", "athlete", date_of_birth=birth_date)
    assert not get_user_model().objects.filter(username="athlete").exists()


def test_adult_can_authenticate_and_logout_revokes_the_cookie(browser, athlete, settings):
    settings.SESSION_COOKIE_SECURE = True
    settings.CSRF_COOKIE_SECURE = True
    assert athlete.check_password(PASSWORD)
    assert not athlete.is_staff
    assert browser.get("/api/auth/me", secure=True).status_code == 401

    token = csrf_token(browser)
    assert login(browser, "").status_code == 403
    response = login(browser, token)
    assert response.status_code == 200
    cookie = response.cookies[settings.SESSION_COOKIE_NAME]
    assert cookie["httponly"] and cookie["secure"] and cookie["samesite"] == "Lax"

    expected_user = {"id": athlete.pk, "username": "athlete"}
    assert response.json()["user"] == expected_user
    assert browser.get("/api/auth/me", secure=True).json() == expected_user

    old_token_headers = {"X-CSRFToken": token, "Origin": "https://testserver"}
    assert browser.post("/api/auth/logout", secure=True, headers=old_token_headers).status_code == 403
    headers = {"X-CSRFToken": response.json()["csrf_token"], "Origin": "https://testserver"}
    assert browser.post("/api/auth/logout", secure=True, headers=headers).status_code == 204

    browser.cookies[settings.SESSION_COOKIE_NAME] = cookie.value
    assert browser.get("/api/auth/me", secure=True).status_code == 401
    assert browser.post("/api/auth/logout", secure=True, headers=headers).status_code == 401


@pytest.fixture
def owned_records():
    class DeletionRecord(OwnedModel):
        class Meta:
            app_label = "profile"

    try:
        with connection.schema_editor() as editor:
            editor.create_model(DeletionRecord)
        try:
            yield DeletionRecord._default_manager
        finally:
            with connection.schema_editor() as editor:
                editor.delete_model(DeletionRecord)
    finally:
        del apps.all_models["profile"]["deletionrecord"]
        apps.clear_cache()


@pytest.mark.django_db(transaction=True)
def test_account_deletion_requires_confirmation_and_removes_only_the_current_account(browser, athlete, owned_records):
    users = get_user_model().objects
    other = users.create_user(username="other-athlete")
    owned = owned_records.create(owner=athlete)
    foreign = owned_records.create(owner=other)

    def delete_account(payload, token=""):
        return browser.post(
            "/api/auth/delete-account",
            payload,
            content_type="application/json",
            secure=True,
            headers={"X-CSRFToken": token, "Origin": "https://testserver"},
        )

    assert delete_account({"password": PASSWORD}).status_code == 401
    token = login(browser, csrf_token(browser)).json()["csrf_token"]
    cookie_name = settings.SESSION_COOKIE_NAME
    current_key = browser.cookies[cookie_name].value

    second_browser = Client()
    second_browser.force_login(athlete)
    second_key = second_browser.cookies[cookie_name].value
    expired_browser = Client()
    expired_browser.force_login(athlete)
    expired_key = expired_browser.cookies[cookie_name].value
    Session.objects.filter(pk=expired_key).update(expire_date=timezone.now())

    other_browser = Client()
    other_browser.force_login(other)

    assert delete_account({"password": PASSWORD}).status_code == 403
    assert delete_account({}, token).status_code == 400
    assert delete_account({"password": "wrong password"}, token).status_code == 400
    assert owned_records.filter(pk=owned.pk).exists()
    assert second_browser.get("/api/auth/me").status_code == 200

    response = delete_account({"password": PASSWORD, "username": other.username}, token)
    assert response.status_code == 204
    assert response.cookies[cookie_name]["max-age"] == 0
    assert not users.filter(pk=athlete.pk).exists()
    assert not owned_records.filter(pk=owned.pk).exists()
    assert not Session.objects.filter(pk__in=[current_key, second_key, expired_key]).exists()
    assert second_browser.get("/api/auth/me").status_code == 401
    assert login(browser, csrf_token(browser)).status_code == 401

    assert owned_records.filter(pk=foreign.pk, owner=other).exists()
    assert other_browser.get("/api/auth/me").json()["id"] == other.pk


def test_login_rate_limit_applies_across_clients_and_usernames(browser, athlete, settings):
    settings.LOGIN_MAX_ATTEMPTS = 2
    settings.LOGIN_WINDOW_SECONDS = 60
    first = login(browser, csrf_token(browser), password="wrong password")
    assert first.status_code == 401

    same_address = Client(enforce_csrf_checks=True, REMOTE_ADDR=browser.defaults["REMOTE_ADDR"])
    token = csrf_token(same_address)
    second = login(same_address, token, username="unknown-athlete")
    assert second.status_code == 401
    assert second.json() == first.json()

    limited = login(same_address, token)
    assert limited.status_code == 429
    assert 1 <= int(limited.headers["Retry-After"]) <= settings.LOGIN_WINDOW_SECONDS
    assert settings.SESSION_COOKIE_NAME not in limited.cookies

    different_address = Client(enforce_csrf_checks=True, REMOTE_ADDR=str(IPv6Address(uuid4().int)))
    assert login(different_address, csrf_token(different_address)).status_code == 200


def test_login_returns_503_when_rate_limiter_is_unavailable(browser, athlete, monkeypatch):
    def unavailable(_address):
        raise ConnectionError()

    monkeypatch.setattr("apps.identity.views.reserve_login_attempt", unavailable)
    response = login(browser, csrf_token(browser))
    assert response.status_code == 503
    assert settings.SESSION_COOKIE_NAME not in response.cookies
