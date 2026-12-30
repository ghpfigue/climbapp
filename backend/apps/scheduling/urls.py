from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import (
    FreeTimeView,
    OccasionalActivityViewSet,
    OccurrencesView,
    RecurringActivityViewSet,
    ScheduleConstraintViewSet,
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
router.register(
    "constraints", ScheduleConstraintViewSet, basename="schedule-constraint"
)

urlpatterns = [
    path("occurrences", OccurrencesView.as_view(), name="schedule-occurrences"),
    path("free-time", FreeTimeView.as_view(), name="schedule-free-time"),
    *router.urls,
]
