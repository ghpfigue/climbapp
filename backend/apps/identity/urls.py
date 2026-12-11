from django.urls import path

from . import views


urlpatterns = [
    path("csrf", views.csrf, name="auth-csrf"),
    path("login", views.login, name="auth-login"),
    path("me", views.me, name="auth-me"),
    path("logout", views.logout, name="auth-logout"),
    path("delete-account", views.delete_account, name="auth-delete-account"),
]
