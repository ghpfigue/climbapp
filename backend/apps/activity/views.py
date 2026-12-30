from django.contrib.auth import get_user_model
from django.db import transaction

from apps.identity.viewsets import OwnedModelViewSet

from .models import GeneralActivity
from .serializers import GeneralActivitySerializer


class GeneralActivityViewSet(OwnedModelViewSet[GeneralActivity]):
    queryset = GeneralActivity.objects.select_related("completion__occasional_activity")
    serializer_class = GeneralActivitySerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self.lock_athlete(request)
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.lock_athlete(request)
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def perform_destroy(self, instance):
        completion = instance.completion
        super().perform_destroy(instance)
        if completion is not None:
            completion.delete()

    def lock_athlete(self, request):
        """Serialize writes, so concurrent retries cannot both pass validation."""
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
