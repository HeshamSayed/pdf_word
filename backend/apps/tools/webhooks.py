"""
Webhook system for API users
Allows PRO users to receive callbacks when conversions complete
"""

from django.db import models
from django.contrib.auth import get_user_model
import requests
import json
import hmac
import hashlib

User = get_user_model()


class Webhook(models.Model):
    """Webhook endpoints for API users"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='webhooks')
    url = models.URLField(max_length=500)
    secret = models.CharField(max_length=64)  # For signing payloads

    # Events to subscribe to
    events = models.JSONField(default=list)  # ['conversion.completed', 'conversion.failed', etc.]

    is_active = models.BooleanField(default=True)

    # Stats
    total_deliveries = models.IntegerField(default=0)
    successful_deliveries = models.IntegerField(default=0)
    failed_deliveries = models.IntegerField(default=0)
    last_delivery_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'webhooks'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.url}"

    def send_event(self, event_type, payload):
        """
        Send webhook event to endpoint
        """
        if not self.is_active:
            return False

        if event_type not in self.events:
            return False

        # Prepare payload
        webhook_payload = {
            'event': event_type,
            'timestamp': timezone.now().isoformat(),
            'data': payload
        }

        # Sign payload
        signature = self.sign_payload(webhook_payload)

        # Send POST request
        try:
            response = requests.post(
                self.url,
                json=webhook_payload,
                headers={
                    'Content-Type': 'application/json',
                    'X-Webhook-Signature': signature,
                    'User-Agent': 'PDF-Tools-Webhook/1.0'
                },
                timeout=10
            )

            # Update stats
            self.total_deliveries += 1
            self.last_delivery_at = timezone.now()

            if response.status_code in [200, 201, 202, 204]:
                self.successful_deliveries += 1
                self.save()

                # Log success
                WebhookDelivery.objects.create(
                    webhook=self,
                    event_type=event_type,
                    payload=webhook_payload,
                    status_code=response.status_code,
                    success=True
                )
                return True
            else:
                self.failed_deliveries += 1
                self.save()

                # Log failure
                WebhookDelivery.objects.create(
                    webhook=self,
                    event_type=event_type,
                    payload=webhook_payload,
                    status_code=response.status_code,
                    success=False,
                    error_message=f"HTTP {response.status_code}: {response.text[:500]}"
                )
                return False

        except Exception as e:
            self.failed_deliveries += 1
            self.save()

            # Log exception
            WebhookDelivery.objects.create(
                webhook=self,
                event_type=event_type,
                payload=webhook_payload,
                success=False,
                error_message=str(e)[:500]
            )
            return False

    def sign_payload(self, payload):
        """
        Create HMAC signature for payload verification
        """
        payload_str = json.dumps(payload, sort_keys=True)
        signature = hmac.new(
            self.secret.encode(),
            payload_str.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature


class WebhookDelivery(models.Model):
    """Log of webhook deliveries"""

    webhook = models.ForeignKey(Webhook, on_delete=models.CASCADE, related_name='deliveries')
    event_type = models.CharField(max_length=50)
    payload = models.JSONField()

    status_code = models.IntegerField(null=True, blank=True)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'webhook_deliveries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['webhook', '-created_at']),
        ]

    def __str__(self):
        return f"{self.event_type} - {'Success' if self.success else 'Failed'}"


from django.utils import timezone
