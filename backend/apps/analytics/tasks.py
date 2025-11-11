"""
Analytics Celery tasks
"""

from celery import shared_task
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum, Avg
from datetime import timedelta
from apps.tools.models import Conversion
from apps.subscriptions.models import Subscription, Payment
from .models import DailyMetrics, ToolUsage

User = get_user_model()


@shared_task
def update_analytics():
    """
    Update analytics data
    Runs every 15 minutes via Celery Beat
    """
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)

    # Update today's metrics
    update_daily_metrics(today)

    # Finalize yesterday's metrics if not already done
    update_daily_metrics(yesterday)

    # Update tool usage
    update_tool_usage(today)

    return {'status': 'success', 'date': str(today)}


def update_daily_metrics(date):
    """Update metrics for a specific date"""

    # Get or create metrics record
    metrics, created = DailyMetrics.objects.get_or_create(date=date)

    # User metrics
    metrics.total_users = User.objects.filter(created_at__date__lte=date).count()
    metrics.new_users = User.objects.filter(created_at__date=date).count()
    metrics.active_users = User.objects.filter(
        conversions__created_at__date=date
    ).distinct().count()
    metrics.pro_users = User.objects.filter(
        subscription_tier='PRO',
        created_at__date__lte=date
    ).count()
    metrics.trial_users = User.objects.filter(
        subscription_tier='TRIAL',
        trial_start_date__date__lte=date,
        trial_end_date__date__gte=date
    ).count()

    # Conversion metrics
    conversions_today = Conversion.objects.filter(created_at__date=date)
    metrics.total_conversions = conversions_today.count()
    metrics.successful_conversions = conversions_today.filter(status='COMPLETED').count()
    metrics.failed_conversions = conversions_today.filter(status='FAILED').count()

    avg_time = conversions_today.filter(
        status='COMPLETED'
    ).aggregate(Avg('processing_time'))['processing_time__avg']
    metrics.avg_processing_time = avg_time or 0

    # Revenue metrics
    payments_today = Payment.objects.filter(created_at__date=date, status='SUCCEEDED')
    metrics.revenue = payments_today.aggregate(Sum('amount'))['amount__sum'] or 0

    # Subscription metrics
    metrics.new_subscriptions = Subscription.objects.filter(
        created_at__date=date,
        status='ACTIVE'
    ).count()
    metrics.cancelled_subscriptions = Subscription.objects.filter(
        cancelled_at__date=date
    ).count()

    # Calculate MRR
    active_subs = Subscription.objects.filter(
        status='ACTIVE',
        created_at__date__lte=date
    ).count()
    metrics.mrr = active_subs * 9.99  # PRO plan price

    # Storage metrics
    metrics.files_processed = conversions_today.count()
    total_size = conversions_today.aggregate(
        Sum('input_file_size')
    )['input_file_size__sum'] or 0
    metrics.total_storage_used = total_size

    metrics.save()

    return metrics


def update_tool_usage(date):
    """Update tool usage statistics for a specific date"""

    from apps.tools.models import Conversion

    # Get all tools
    tools = Conversion.objects.filter(
        created_at__date=date
    ).values_list('tool', flat=True).distinct()

    for tool in tools:
        conversions = Conversion.objects.filter(
            created_at__date=date,
            tool=tool
        )

        usage, created = ToolUsage.objects.get_or_create(
            date=date,
            tool=tool
        )

        usage.usage_count = conversions.count()
        usage.unique_users = conversions.values('user').distinct().count()

        successful = conversions.filter(status='COMPLETED').count()
        usage.success_rate = (successful / usage.usage_count * 100) if usage.usage_count > 0 else 0

        avg_time = conversions.filter(
            status='COMPLETED'
        ).aggregate(Avg('processing_time'))['processing_time__avg']
        usage.avg_processing_time = avg_time or 0

        avg_size = conversions.aggregate(
            Avg('input_file_size')
        )['input_file_size__avg']
        usage.avg_file_size = avg_size or 0

        usage.save()
