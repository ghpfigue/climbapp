from rest_framework.routers import SimpleRouter

from .views import EquipmentTypeViewSet, LocationViewSet


router = SimpleRouter(trailing_slash=False)
router.register("locations", LocationViewSet, basename="location")
router.register("equipment-types", EquipmentTypeViewSet, basename="equipment-type")

urlpatterns = router.urls
