"""Celery application configuration."""

from celery import Celery
from celery.schedules import crontab

from src.shared.config import settings

# Create Celery app
celery_app = Celery(
    "email_platform",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Configure Celery
celery_app.conf.update(
    # Serialization
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    accept_content=settings.CELERY_ACCEPT_CONTENT,
    result_serializer=settings.CELERY_RESULT_SERIALIZER,
    timezone=settings.CELERY_TIMEZONE,
    
    # Task configuration
    task_track_started=settings.CELERY_TASK_TRACK_STARTED,
    task_time_limit=settings.CELERY_TASK_TIME_LIMIT,
    task_soft_time_limit=settings.CELERY_TASK_SOFT_TIME_LIMIT,
    
    # Result backend
    result_expires=3600,  # Results expire after 1 hour
    
    # Worker configuration
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    
    # Beat schedule (scheduled tasks)
    beat_schedule={
        # Example: Run discovery job at 2 AM UTC daily
        # 'discovery-job': {
        #     'task': 'tasks.discovery.run_discovery',
        #     'schedule': crontab(hour=2, minute=0),
        # },
    },
)

# Auto-discover tasks from tasks module
celery_app.autodiscover_tasks(["src.tasks"])


@celery_app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup."""
    print(f"Request: {self.request!r}")
