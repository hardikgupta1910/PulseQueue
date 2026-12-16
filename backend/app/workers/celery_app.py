from celery import Celery

from app.config import settings

celery_app = Celery(
    "pulsequeue",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=270,
    broker_connection_retry_on_startup=True,
)

celery_app.autodiscover_tasks(["app.workers"])