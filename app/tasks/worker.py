from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "file_tasks",
    broker=settings.celery_broker,
    backend=settings.celery_backend,
)
celery_app.conf.update(task_ignore_result=False, timezone="UTC")
