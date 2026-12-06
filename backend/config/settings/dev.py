import os

from .base import *  # noqa: F403
from .base import postgres_database


DEBUG = True
SECRET_KEY = "climbapp-development-only"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

DATABASES = postgres_database(
    name=os.getenv("POSTGRES_DB", "climbapp"),
    user=os.getenv("POSTGRES_USER", "climbapp"),
    password=os.getenv("POSTGRES_PASSWORD", "climbapp_dev"),
    host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
    port=os.getenv("POSTGRES_PORT", "15432"),
)
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
