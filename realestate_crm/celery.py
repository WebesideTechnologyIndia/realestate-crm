from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project.settings')

app = Celery('your_project')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Periodic Tasks
app.conf.beat_schedule = {
    'sync-meta-leads-every-2-hours': {
        'task': 'meta_integration.tasks.auto_sync_all_campaigns',
        'schedule': crontab(minute=0, hour='*/2'),  # Every 2 hours
    },
}