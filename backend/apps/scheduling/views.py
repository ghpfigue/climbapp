from apps.identity.viewsets import OwnedModelViewSet

from .models import RecurringActivity
from .serializers import RecurringActivitySerializer


class RecurringActivityViewSet(OwnedModelViewSet[RecurringActivity]):
    queryset = RecurringActivity.objects.all()
    serializer_class = RecurringActivitySerializer
