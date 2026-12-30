from rest_framework.routers import SimpleRouter

from .views import TrainingSessionViewSet


router = SimpleRouter(trailing_slash=False)
router.register("sessions", TrainingSessionViewSet, basename="training-session")

urlpatterns = router.urls
