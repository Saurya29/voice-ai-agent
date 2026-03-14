"""
Celery Campaign System - Outbound call task queue
"""
from celery import Celery
from app.config import get_settings

settings = get_settings()

app = Celery(
    "voice_ai_campaigns",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Include tasks after the app object is created to avoid circular import issues
app.conf.update(include=["app.campaigns.tasks"])

celery_app = app  # Keep alias for compatibility

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "check-campaign-schedule": {
            "task": "app.campaigns.tasks.check_scheduled_campaigns",
            "schedule": 60.0,  # Check every minute
        },
        "send-appointment-reminders": {
            "task": "app.campaigns.tasks.send_appointment_reminders",
            "schedule": 3600.0,  # Check every hour
        },
    },
)
