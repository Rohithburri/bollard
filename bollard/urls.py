from django.urls import path
from .views import voice_assistant

urlpatterns = [
    path("voice-assistant/", voice_assistant),
]