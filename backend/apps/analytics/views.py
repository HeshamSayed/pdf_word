"""
Analytics views for dashboard and metrics
"""

from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum, Avg, Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from apps.tools.models import Conversion
from apps.subscriptions.models import Subscription, Payment
from .models import DailyMetrics, ToolUsage

User = get_user_model()


@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_metrics(request):
    """Get comprehensive dashboard metrics"""

    today = timezone.now().date()
    last_30_days = today - timedelta(days=30)

    # User metrics
    total_users = User.objects.count()
    pro_users = User.objects.filter(subscription_tier='PRO').count()
    trial_users = User.objects.filter(subscription_tier='TRIAL').count()
    new_users_30d = User.objects.filter(created_at__gte=last_30_days).count()

    # Conversion metrics
    total_conversions = Conversion.objects.count()
    successful_conversions = Conversion.objects.filter(status='COMPLETED').count()
    conversions_30d = Conversion.objects.filter(created_at__gte=last_30_days).count()

    avg_processing_time = Conversion.objects.filter(
        status='COMPLETED'
    ).aggregate(Avg('processing_time'))['processing_time__avg'] or 0

    # Revenue metrics
    total_revenue = Payment.objects.filter(
        status='SUCCEEDED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    revenue_30d = Payment.objects.filter(
        status='SUCCEEDED',
        created_at__gte=last_30_days
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    # MRR (Monthly Recurring Revenue)
    active_subscriptions = Subscription.objects.filter(status='ACTIVE').count()
    mrr = active_subscriptions * 9.99  # PRO plan price

    # Tool usage
    popular_tools = Conversion.objects.filter(
        created_at__gte=last_30_days
    ).values('tool').annotate(
        count=Count('id')
    ).order_by('-count')[:5]

    # Success rate
    success_rate = (successful_conversions / total_conversions * 100) if total_conversions > 0 else 0

    return Response({
        'users': {
            'total': total_users,
            'pro': pro_users,
            'trial': trial_users,
            'new_30d': new_users_30d,
        },
        'conversions': {
            'total': total_conversions,
            'successful': successful_conversions,
            'last_30_days': conversions_30d,
            'success_rate': round(success_rate, 2),
            'avg_processing_time': round(avg_processing_time, 2),
        },
        'revenue': {
            'total': float(total_revenue),
            'last_30_days': float(revenue_30d),
            'mrr': float(mrr),
            'active_subscriptions': active_subscriptions,
        },
        'popular_tools': list(popular_tools),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_analytics(request):
    """Get analytics for the current user"""
    user = request.user

    # User's conversion history
    total_conversions = user.conversions.count()
    successful_conversions = user.conversions.filter(status='COMPLETED').count()

    # File size processed
    total_size = user.conversions.aggregate(
        Sum('input_file_size')
    )['input_file_size__sum'] or 0

    # Favorite tools
    favorite_tools = user.conversions.values('tool').annotate(
        count=Count('id')
    ).order_by('-count')[:3]

    # Savings from PRO (ads blocked)
    estimated_savings = user.ads_blocked_count * 0.01  # Rough estimate

    return Response({
        'conversions': {
            'total': total_conversions,
            'successful': successful_conversions,
            'daily_remaining': 2 - user.daily_conversions if not user.is_pro else 'Unlimited',
        },
        'storage': {
            'total_processed_mb': round(total_size / (1024 * 1024), 2),
        },
        'favorite_tools': list(favorite_tools),
        'subscription': {
            'tier': user.subscription_tier,
            'is_pro': user.is_pro,
            'ads_blocked': user.ads_blocked_count,
            'estimated_savings': f'${estimated_savings:.2f}',
        }
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def revenue_chart(request):
    """Get revenue data for charting"""
    days = int(request.GET.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)

    # Get daily revenue
    daily_revenue = DailyMetrics.objects.filter(
        date__gte=start_date
    ).values('date', 'revenue', 'new_subscriptions').order_by('date')

    return Response(list(daily_revenue))


@api_view(['GET'])
@permission_classes([IsAdminUser])
def conversion_chart(request):
    """Get conversion data for charting"""
    days = int(request.GET.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)

    daily_conversions = DailyMetrics.objects.filter(
        date__gte=start_date
    ).values('date', 'total_conversions', 'successful_conversions', 'failed_conversions').order_by('date')

    return Response(list(daily_conversions))


@api_view(['GET'])
@permission_classes([IsAdminUser])
def tool_usage_stats(request):
    """Get tool usage statistics"""
    days = int(request.GET.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)

    tool_stats = ToolUsage.objects.filter(
        date__gte=start_date
    ).values('tool').annotate(
        total_usage=Sum('usage_count'),
        avg_success_rate=Avg('success_rate'),
        avg_time=Avg('avg_processing_time')
    ).order_by('-total_usage')

    return Response(list(tool_stats))
