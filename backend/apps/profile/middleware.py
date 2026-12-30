from django.utils import timezone, translation

from .models import AthleteProfile


class ProfilePreferencesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            preferences = (
                AthleteProfile.objects.filter(user=request.user)
                .values("language", "time_zone")
                .first()
            )
            if preferences is not None:
                translation.activate(preferences["language"])
                timezone.activate(preferences["time_zone"])
            else:
                # The profile is created lazily; until then, use the zone it will start with.
                timezone.activate(AthleteProfile._meta.get_field("time_zone").get_default())

        try:
            return self.get_response(request)
        finally:
            translation.deactivate()
            timezone.deactivate()
