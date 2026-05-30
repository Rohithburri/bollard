import json
from channels.generic.websocket import AsyncWebsocketConsumer

class BollardConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("bollard_group", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("bollard_group", self.channel_name)

    async def bollard_notification(self, event):
        await self.send(text_data=json.dumps(event["data"]))