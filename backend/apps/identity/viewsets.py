from typing import TypeVar

from django.db.models import QuerySet
from rest_framework.serializers import BaseSerializer
from rest_framework.viewsets import ModelViewSet

from .models import OwnedModel


Owned = TypeVar("Owned", bound=OwnedModel)


class OwnedModelViewSet(ModelViewSet[Owned]):
    """Scope the declared queryset to the authenticated resource owner."""

    def get_queryset(self) -> QuerySet[Owned]:
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        return queryset.filter(owner=user)

    def perform_create(self, serializer: BaseSerializer[Owned]) -> None:
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer: BaseSerializer[Owned]) -> None:
        serializer.save(owner=self.request.user)
