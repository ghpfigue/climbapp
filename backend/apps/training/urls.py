from rest_framework.routers import SimpleRouter

from .views import (
    PlannedSessionViewSet,
    PlanPhaseViewSet,
    PrescribedExerciseViewSet,
    TrainingPlanViewSet,
    TrainingSessionViewSet,
)


router = SimpleRouter(trailing_slash=False)
router.register("plans", TrainingPlanViewSet, basename="training-plan")
router.register(
    r"plans/(?P<plan_pk>\d+)/phases", PlanPhaseViewSet, basename="plan-phase"
)
router.register(
    r"plans/(?P<plan_pk>\d+)/sessions",
    PlannedSessionViewSet,
    basename="planned-session",
)
router.register(
    r"plans/(?P<plan_pk>\d+)/sessions/(?P<session_pk>\d+)/prescriptions",
    PrescribedExerciseViewSet,
    basename="prescribed-exercise",
)
router.register("sessions", TrainingSessionViewSet, basename="training-session")

urlpatterns = router.urls
