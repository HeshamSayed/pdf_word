"""
Real-time WebSocket consumer for live notifications
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model

User = get_user_model()


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time notifications
    Sends updates when conversions complete, payments process, etc.
    """

    async def connect(self):
        self.user = self.scope['user']

        if self.user.is_authenticated:
            # Join user-specific room
            self.room_group_name = f'user_{self.user.id}'

            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )

            await self.accept()

            # Send welcome message
            await self.send(text_data=json.dumps({
                'type': 'connection_established',
                'message': 'Connected to notification service'
            }))
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        data = json.loads(text_data)
        message_type = data.get('type')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong'
            }))

    # Handler for conversion notifications
    async def conversion_update(self, event):
        """Send conversion update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'conversion_update',
            'conversion_id': event['conversion_id'],
            'status': event['status'],
            'progress': event.get('progress', 0),
            'message': event.get('message', '')
        }))

    async def conversion_completed(self, event):
        """Send conversion completed notification"""
        await self.send(text_data=json.dumps({
            'type': 'conversion_completed',
            'conversion_id': event['conversion_id'],
            'download_url': event['download_url'],
            'message': 'Your conversion is ready for download!'
        }))

    async def conversion_failed(self, event):
        """Send conversion failed notification"""
        await self.send(text_data=json.dumps({
            'type': 'conversion_failed',
            'conversion_id': event['conversion_id'],
            'error': event['error'],
            'message': 'Conversion failed. Please try again.'
        }))

    async def subscription_update(self, event):
        """Send subscription update notification"""
        await self.send(text_data=json.dumps({
            'type': 'subscription_update',
            'subscription_tier': event['tier'],
            'message': event['message']
        }))

    async def system_notification(self, event):
        """Send system-wide notification"""
        await self.send(text_data=json.dumps({
            'type': 'system_notification',
            'title': event['title'],
            'message': event['message'],
            'severity': event.get('severity', 'info')
        }))


class AdminConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for admin dashboard
    Real-time metrics and monitoring
    """

    async def connect(self):
        self.user = self.scope['user']

        if self.user.is_authenticated and self.user.is_staff:
            self.room_group_name = 'admin_dashboard'

            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )

            await self.accept()
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def metrics_update(self, event):
        """Send real-time metrics to admin dashboard"""
        await self.send(text_data=json.dumps({
            'type': 'metrics_update',
            'metrics': event['metrics']
        }))

    async def alert(self, event):
        """Send alert to admin"""
        await self.send(text_data=json.dumps({
            'type': 'alert',
            'severity': event['severity'],
            'message': event['message'],
            'timestamp': event['timestamp']
        }))
