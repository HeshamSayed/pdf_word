from django.contrib import admin
from .models import DailyMetrics, ToolUsage


@admin.register(DailyMetrics)
class DailyMetricsAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_users', 'total_conversions', 'revenue', 'mrr']
    list_filter = ['date']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ToolUsage)
class ToolUsageAdmin(admin.ModelAdmin):
    list_display = ['date', 'tool', 'usage_count', 'success_rate', 'avg_processing_time']
    list_filter = ['date', 'tool']
    date_hierarchy = 'date'
