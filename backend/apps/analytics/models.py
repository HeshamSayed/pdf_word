"""
Analytics models for tracking metrics
"""

from django.db import models


class DailyMetrics(models.Model):
    """Daily aggregated metrics"""

    date = models.DateField(unique=True)

    # User metrics
    total_users = models.IntegerField(default=0)
    new_users = models.IntegerField(default=0)
    active_users = models.IntegerField(default=0)
    pro_users = models.IntegerField(default=0)
    trial_users = models.IntegerField(default=0)

    # Conversion metrics
    total_conversions = models.IntegerField(default=0)
    successful_conversions = models.IntegerField(default=0)
    failed_conversions = models.IntegerField(default=0)
    avg_processing_time = models.FloatField(default=0)

    # Revenue metrics
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    new_subscriptions = models.IntegerField(default=0)
    cancelled_subscriptions = models.IntegerField(default=0)
    mrr = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Monthly Recurring Revenue

    # Storage metrics
    files_processed = models.IntegerField(default=0)
    total_storage_used = models.BigIntegerField(default=0)  # in bytes

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'daily_metrics'
        ordering = ['-date']

    def __str__(self):
        return f"Metrics for {self.date}"


class ToolUsage(models.Model):
    """Track usage of different tools"""

    date = models.DateField()
    tool = models.CharField(max_length=20)

    usage_count = models.IntegerField(default=0)
    unique_users = models.IntegerField(default=0)
    success_rate = models.FloatField(default=0)
    avg_processing_time = models.FloatField(default=0)
    avg_file_size = models.BigIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'tool_usage'
        unique_together = ['date', 'tool']
        ordering = ['-date', 'tool']

    def __str__(self):
        return f"{self.tool} on {self.date}: {self.usage_count} uses"
