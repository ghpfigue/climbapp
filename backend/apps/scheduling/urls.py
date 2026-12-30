from rest_framework.routers import SimpleRouter

from .views import (
    OccasionalActivityViewSet,
    RecurringActivityViewSet,
    TemporaryModificationViewSet,
)


router = SimpleRouter(trailing_slash=False)
router.register(
    "recurring-activities", RecurringActivityViewSet, basename="recurring-activity"
)
router.register(
    "occasional-activities", OccasionalActivityViewSet, basename="occasional-activity"
)
router.register(
    "temporary-modifications",
    TemporaryModificationViewSet,
    basename="temporary-modification",
)

urlpatterns = router.urls
