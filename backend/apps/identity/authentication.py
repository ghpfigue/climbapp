from drf_spectacular.authentication import SessionScheme
from rest_framework.authentication import SessionAuthentication


class CookieSessionAuthentication(SessionAuthentication):
    challenge = "Session"

    def authenticate_header(self, request):
        # DRF uses 401 for missing credentials when the authenticator supplies a challenge.
        return self.challenge


class CookieSessionScheme(SessionScheme):
    target_class = "apps.identity.authentication.CookieSessionAuthentication"
