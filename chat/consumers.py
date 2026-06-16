import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type', 'message')

        if message_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'user_id': self.scope['user'].id,
                    'username': self.scope['user'].get_full_name(),
                }
            )
        else:
            contenu = data.get('contenu', '')
            message = await self.save_message(contenu)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message_id': message.id,
                    'contenu': contenu,
                    'auteur_id': self.scope['user'].id,
                    'auteur': self.scope['user'].get_full_name(),
                    'horodatage': message.horodatage.isoformat(),
                }
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message_id': event['message_id'],
            'contenu': event['contenu'],
            'auteur_id': event['auteur_id'],
            'auteur': event['auteur'],
            'horodatage': event['horodatage'],
        }))

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'user_id': event['user_id'],
            'username': event['username'],
        }))

    @database_sync_to_async
    def save_message(self, contenu):
        from chat.models import Message, Conversation
        conversation = Conversation.objects.get(id=self.conversation_id)
        return Message.objects.create(
            conversation=conversation,
            auteur=self.scope['user'],
            contenu=contenu,
        )
