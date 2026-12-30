from rest_framework.routers import SimpleRouter

from .views import PlanPhaseViewSet, TrainingPlanViewSet


router = SimpleRouter(trailing_slash=False)
router.register("plans", TrainingPlanViewSet, basename="training-plan")
router.register(
    r"plans/(?P<plan_pk>\d+)/phases", PlanPhaseViewSet, basename="plan-phase"
)

urlpatterns = router.urls
