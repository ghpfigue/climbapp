from rest_framework.routers import SimpleRouter

from .views import ClimbingSessionViewSet


router = SimpleRouter(trailing_slash=False)
router.register("sessions", ClimbingSessionViewSet, basename="climbing-session")

urlpatterns = router.urls
