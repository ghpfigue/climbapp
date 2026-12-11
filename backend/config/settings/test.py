from .dev import *  # noqa: F403


DEBUG = False
SECRET_KEY = "climbapp-testing-only"

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_STORE_EAGER_RESULT = True
