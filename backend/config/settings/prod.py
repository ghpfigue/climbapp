import os

from .base import *  # noqa: F403
from .base import postgres_database


SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [host.strip() for host in os.environ["DJANGO_ALLOWED_HOSTS"].split(",")]
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True

DATABASES = postgres_database(
    name=os.environ["POSTGRES_DB"],
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.environ["POSTGRES_HOST"],
    port=os.getenv("POSTGRES_PORT", "5432"),
)
REDIS_URL = os.environ["REDIS_URL"]
