from rest_framework.routers import SimpleRouter

from .views import PlanPhaseViewSet, TrainingPlanViewSet, TrainingSessionViewSet


router = SimpleRouter(trailing_slash=False)
router.register("plans", TrainingPlanViewSet, basename="training-plan")
router.register(
    r"plans/(?P<plan_pk>\d+)/phases", PlanPhaseViewSet, basename="plan-phase"
)
router.register("sessions", TrainingSessionViewSet, basename="training-session")

urlpatterns = router.urls
