"""URL patterns for the support app."""

from django.urls import path

from .views import SupportChatView, UIView, health_check

app_name = "support"

urlpatterns = [
    path("", UIView.as_view(), name="ui"),
    path("support/chat", SupportChatView.as_view(), name="chat"),
    path("health", health_check, name="health"),
]
