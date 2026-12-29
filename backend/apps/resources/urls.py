from rest_framework.routers import SimpleRouter

from .views import EquipmentItemViewSet, EquipmentTypeViewSet, LocationViewSet


router = SimpleRouter(trailing_slash=False)
router.register("locations", LocationViewSet, basename="location")
router.register("equipment-types", EquipmentTypeViewSet, basename="equipment-type")
router.register("equipment-items", EquipmentItemViewSet, basename="equipment-item")

urlpatterns = router.urls
