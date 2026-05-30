import os
import json
import paho.mqtt.client as mqtt
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

MQTT_HOST = os.getenv("MQTT_HOST", "broker.hivemq.com")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))

client = mqtt.Client()

def connect_mqtt():
    client.connect(MQTT_HOST, MQTT_PORT, 60)

def send_bollard_command(action):
    connect_mqtt()

    if action == "OPEN_BOLLARD":
        topic = "smartbollard/command"
        payload = "OPEN"
        message = "Bollard opened"

    elif action == "CLOSE_BOLLARD":
        topic = "smartbollard/command"
        payload = "CLOSE"
        message = "Bollard closed"

    elif action == "EMERGENCY_MODE":
        topic = "smartbollard/command"
        payload = "EMERGENCY"
        message = "Emergency mode activated"

    else:
        return {
            "success": False,
            "message": "Invalid command"
        }

    client.publish(topic, payload)

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "bollard_group",
        {
            "type": "bollard_notification",
            "data": {
                "status": "success",
                "action": action,
                "message": message,
            },
        },
    )

    return {
        "success": True,
        "message": message,
        "mqtt_topic": topic,
        "mqtt_payload": payload,
    }