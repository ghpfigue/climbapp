import os

from celery.schedules import crontab

from ..structured_logging import LOGGING  # noqa: F401


DEBUG = False

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "rest_framework",
    "drf_spectacular",
    "apps.identity",
    "apps.consents",
    "apps.personal_exports",
    "apps.profile",
    "apps.resources",
    "apps.scheduling",
    "apps.exercises",
    "apps.training",
    "apps.climbing",
    "apps.activity",
    "apps.assessments",
    "apps.nutrition",
    "apps.recovery",
    "apps.ai_proposals",
]

MIDDLEWARE = [
    "config.request_logging.RequestLoggingMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.profile.middleware.ProfilePreferencesMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "es"
LANGUAGES = [("es", "Spanish"), ("en", "English")]
USE_I18N = True
TIME_ZONE = "UTC"
USE_TZ = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

AUTH_PASSWORD_MAX_LENGTH = 4096
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_MAX_ATTEMPTS = int(os.getenv("LOGIN_MAX_ATTEMPTS", "5"))
LOGIN_WINDOW_SECONDS = int(os.getenv("LOGIN_WINDOW_SECONDS", "60"))
if LOGIN_MAX_ATTEMPTS < 1 or LOGIN_WINDOW_SECONDS < 1:
    raise ValueError("LOGIN_MAX_ATTEMPTS and LOGIN_WINDOW_SECONDS must be positive")

PROFILE_MAX_ACTIVE_PRIMARY_GOALS = int(
    os.getenv("PROFILE_MAX_ACTIVE_PRIMARY_GOALS", "2")
)
if PROFILE_MAX_ACTIVE_PRIMARY_GOALS < 1:
    raise ValueError("PROFILE_MAX_ACTIVE_PRIMARY_GOALS must be positive")

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.identity.authentication.CookieSessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "ClimbApp API",
    "VERSION": "0.1.0",
    "OAS_VERSION": "3.0.3",
    "SERVE_INCLUDE_SCHEMA": False,
    "ENUM_NAME_OVERRIDES": {
        "HealthStatus": "config.health.HEALTH_STATES",
        "ExerciseCapacityEnum": "apps.exercises.models.Exercise.Capacity",
        "ExerciseParameterCodeEnum": "apps.exercises.models.ExerciseParameter.Code",
        "CapabilityDimensionEnum": "apps.profile.models.CapabilityMeasurement.Dimension",
        "CapabilityUnitEnum": "apps.profile.models.CapabilityMeasurement.Unit",
        "CapabilityConfidenceEnum": "apps.profile.models.CapabilityMeasurement.Confidence",
        "ActivityTypeEnum": "apps.scheduling.models.ScheduledActivity.Type",
        "ProvenanceEnum": "shared_kernel.measurements.Provenance",
        "GeneralActivityTypeEnum": "apps.activity.models.GeneralActivity.Type",
        "GeneralActivityProvenanceEnum": "apps.activity.models.PROVENANCE_CHOICES",
        "CapabilityStatusEnum": "apps.profile.capabilities.Status",
        "ScheduleConstraintTypeEnum": "apps.scheduling.models.ScheduleConstraint.Type",
        "ConstraintSeverityEnum": "apps.scheduling.models.ScheduleConstraint.Severity",
        "TrainingPlanStatusEnum": "apps.training.models.TrainingPlan.Status",
        "TrainingPlanOriginEnum": "apps.training.models.TrainingPlan.Origin",
        "PlanPhaseTypeEnum": "apps.training.models.PlanPhase.Type",
    },
}

CELERY_BROKER_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_TRACK_STARTED = True
CELERY_TIMEZONE = TIME_ZONE
CELERY_WORKER_HIJACK_ROOT_LOGGER = False
CELERY_BEAT_ENABLE_REMOTE_CONTROL = True
CELERY_BEAT_SCHEDULE = {
    "latido": {
        "task": "climbapp.platform.heartbeat",
        "schedule": 60.0,
    },
    "resumen-diario": {
        "task": "climbapp.platform.daily_summary",
        "schedule": crontab(hour=6, minute=0),
    },
    "expired-personal-exports": {
        "task": "climbapp.personal_exports.purge_expired",
        "schedule": crontab(minute=0),
    },
}


def postgres_database(*, name, user, password, host, port):
    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": name,
            "USER": user,
            "PASSWORD": password,
            "HOST": host,
            "PORT": port,
            "OPTIONS": {"connect_timeout": 3},
        }
    }
