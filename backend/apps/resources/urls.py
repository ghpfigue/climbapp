from rest_framework.routers import SimpleRouter

from .views import (
    AvailabilityExceptionViewSet,
    AvailabilityWindowViewSet,
    EquipmentItemViewSet,
    EquipmentTypeViewSet,
    LocationViewSet,
)


router = SimpleRouter(trailing_slash=False)
router.register("locations", LocationViewSet, basename="location")
router.register("equipment-types", EquipmentTypeViewSet, basename="equipment-type")
router.register("equipment-items", EquipmentItemViewSet, basename="equipment-item")
router.register("availability-windows", AvailabilityWindowViewSet, basename="availability-window")
router.register("availability-exceptions", AvailabilityExceptionViewSet, basename="availability-exception")

urlpatterns = router.urls
