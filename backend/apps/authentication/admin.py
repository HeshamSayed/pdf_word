from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'subscription_tier', 'daily_conversions', 'total_conversions', 'created_at']
    list_filter = ['subscription_tier', 'created_at']
    search_fields = ['username', 'email']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Subscription Info', {
            'fields': ('subscription_tier', 'stripe_customer_id', 'stripe_subscription_id')
        }),
        ('Usage Statistics', {
            'fields': ('daily_conversions', 'last_conversion_date', 'total_conversions', 'ads_blocked_count')
        }),
        ('Trial Info', {
            'fields': ('has_trialed', 'trial_start_date', 'trial_end_date')
        }),
    )
