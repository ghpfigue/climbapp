from rest_framework.routers import SimpleRouter

from .views import GeneralActivityViewSet


router = SimpleRouter(trailing_slash=False)
router.register("activities", GeneralActivityViewSet, basename="general-activity")

urlpatterns = router.urls
