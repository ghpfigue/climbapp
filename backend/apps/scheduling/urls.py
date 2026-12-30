from rest_framework.routers import SimpleRouter

from .views import RecurringActivityViewSet


router = SimpleRouter(trailing_slash=False)
router.register(
    "recurring-activities", RecurringActivityViewSet, basename="recurring-activity"
)

urlpatterns = router.urls
