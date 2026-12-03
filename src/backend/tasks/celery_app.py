from celery import Celery
from src.backend.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.CELERY_BROKER_URL or settings.REDIS_URL,
    include=[
        "src.backend.tasks.tasks",
    ],
)

celery_app.conf.beat_schedule = {
    "check-mailings-every-30-seconds": {
        "task": "check_mailing_schedules",
        "schedule": 30.0,
        "options": {"queue": "notifications"},
    },
}

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    task_default_queue="notifications",
    task_ignore_result=True,  # Results per recipient are stored in PostgreSQL.
)
