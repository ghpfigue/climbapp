from rest_framework.routers import SimpleRouter

from .views import RecurringActivityViewSet, ScheduleConstraintViewSet


router = SimpleRouter(trailing_slash=False)
router.register(
    "recurring-activities", RecurringActivityViewSet, basename="recurring-activity"
)
router.register(
    "constraints", ScheduleConstraintViewSet, basename="schedule-constraint"
)

urlpatterns = router.urls
