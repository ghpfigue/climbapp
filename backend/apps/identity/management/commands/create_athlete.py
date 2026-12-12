from datetime import date
from getpass import getpass

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError
from django.utils import timezone


class Command(BaseCommand):
    help = "Create an adult athlete account with an interactively entered password."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--date-of-birth", required=True, help="Date of birth (YYYY-MM-DD)")

    def handle(self, *args, **options):
        try:
            birth_date = date.fromisoformat(options["date_of_birth"])
        except ValueError as exc:
            raise CommandError("Enter a valid date of birth (YYYY-MM-DD).") from exc
        if birth_date.isoformat() != options["date_of_birth"]:
            raise CommandError("Enter a valid date of birth (YYYY-MM-DD).")

        today = timezone.localdate()
        if birth_date > today:
            raise CommandError("Date of birth cannot be in the future.")
        age = today.year - birth_date.year
        if (today.month, today.day) < (birth_date.month, birth_date.day):
            age -= 1
        if age < 18:
            raise CommandError("Athletes must be at least 18 years old.")

        user_model = get_user_model()
        user = user_model(username=user_model.normalize_username(options["username"]))
        try:
            user.full_clean(exclude=["password"])
            password = getpass("Password: ")
            if password != getpass("Password (again): "):
                raise CommandError("Passwords do not match.")
            if len(password) > settings.AUTH_PASSWORD_MAX_LENGTH:
                raise CommandError(f"Passwords may contain at most {settings.AUTH_PASSWORD_MAX_LENGTH} characters.")
            validate_password(password, user)
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc

        user.set_password(password)
        try:
            user.save(force_insert=True)
        except IntegrityError:
            if user_model.objects.filter(username=user.username).exists():
                raise CommandError("This username is already in use.") from None
            raise
        self.stdout.write(self.style.SUCCESS(f"Athlete account created: {user.get_username()}"))
