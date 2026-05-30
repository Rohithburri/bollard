from django.urls import path
from bollard.consumers import BollardConsumer

websocket_urlpatterns = [
    path("ws/bollard/", BollardConsumer.as_asgi()),
]