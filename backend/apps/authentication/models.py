"""
Authentication models for user management
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Extended user model with subscription and usage tracking"""

    email = models.EmailField(unique=True)
    subscription_tier = models.CharField(
        max_length=20,
        choices=[('FREE', 'Free'), ('PRO', 'Pro'), ('TRIAL', 'Trial')],
        default='FREE'
    )
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)

    # Usage tracking
    daily_conversions = models.IntegerField(default=0)
    last_conversion_date = models.DateField(null=True, blank=True)
    total_conversions = models.IntegerField(default=0)

    # Trial tracking
    has_trialed = models.BooleanField(default=False)
    trial_start_date = models.DateTimeField(null=True, blank=True)
    trial_end_date = models.DateTimeField(null=True, blank=True)

    # Analytics
    ads_blocked_count = models.IntegerField(default=0)
    total_file_size_processed = models.BigIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.email

    @property
    def is_pro(self):
        """Check if user has PRO subscription"""
        return self.subscription_tier in ['PRO', 'TRIAL']

    @property
    def is_trial_active(self):
        """Check if trial is active"""
        if self.subscription_tier == 'TRIAL' and self.trial_end_date:
            return timezone.now() < self.trial_end_date
        return False

    def can_convert(self):
        """Check if user can perform conversion based on tier limits"""
        from django.conf import settings

        # Pro users have unlimited conversions
        if self.is_pro:
            return True

        # Reset daily counter if it's a new day
        today = timezone.now().date()
        if self.last_conversion_date != today:
            self.daily_conversions = 0
            self.last_conversion_date = today
            self.save(update_fields=['daily_conversions', 'last_conversion_date'])

        # Check against free tier limit
        limit = settings.SUBSCRIPTION_PLANS['FREE']['daily_limit']
        return self.daily_conversions < limit

    def increment_conversion(self):
        """Increment conversion counters"""
        self.daily_conversions += 1
        self.total_conversions += 1
        self.last_conversion_date = timezone.now().date()
        self.save(update_fields=['daily_conversions', 'total_conversions', 'last_conversion_date'])
