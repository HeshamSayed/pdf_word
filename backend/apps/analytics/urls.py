"""
URL patterns for analytics
"""

from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('dashboard/', views.dashboard_metrics, name='dashboard'),
    path('user/', views.user_analytics, name='user_analytics'),
    path('revenue/', views.revenue_chart, name='revenue_chart'),
    path('conversions/', views.conversion_chart, name='conversion_chart'),
    path('tools/', views.tool_usage_stats, name='tool_usage'),
]
