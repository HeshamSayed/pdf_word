"""
Celery configuration for PDF Tools Platform
"""

import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('pdf_tools')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    'cleanup-old-files': {
        'task': 'apps.tools.tasks.cleanup_old_files',
        'schedule': crontab(minute=0),  # Run every hour
    },
    'update-analytics': {
        'task': 'apps.analytics.tasks.update_analytics',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
}
