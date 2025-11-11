"""
API Token management for PRO users
"""

import secrets
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class APIToken(models.Model):
    """API tokens for PRO users"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='api_tokens')
    name = models.CharField(max_length=100)
    token = models.CharField(max_length=64, unique=True, editable=False)

    # Usage tracking
    calls_made = models.IntegerField(default=0)
    calls_limit = models.IntegerField(default=1000)  # per month

    # Status
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'api_tokens'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = self.generate_token()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_token():
        """Generate a secure random token"""
        return secrets.token_urlsafe(48)

    def can_make_call(self):
        """Check if token can make more API calls"""
        if not self.is_active:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        if self.calls_made >= self.calls_limit:
            return False
        return True

    def increment_usage(self):
        """Increment API call counter"""
        from django.utils import timezone
        self.calls_made += 1
        self.last_used_at = timezone.now()
        self.save(update_fields=['calls_made', 'last_used_at'])

    def reset_monthly_usage(self):
        """Reset monthly usage counter"""
        self.calls_made = 0
        self.save(update_fields=['calls_made'])
