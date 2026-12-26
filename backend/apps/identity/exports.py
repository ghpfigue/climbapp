from django.contrib.auth.models import AbstractUser


def export_account(owner: AbstractUser) -> dict[str, object]:
    return {
        "id": owner.pk,
        "username": owner.get_username(),
        "first_name": owner.first_name,
        "last_name": owner.last_name,
        "email": owner.email,
        "date_joined": owner.date_joined,
        "last_login": owner.last_login,
    }
