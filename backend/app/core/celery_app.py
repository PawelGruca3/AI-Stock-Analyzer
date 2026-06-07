from __future__ import annotations

from celery import Celery

from app.core.config import settings


celery_app = Celery(
    "stockai",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.tasks.stock_tasks",
        "app.tasks.prediction_tasks",
        "app.tasks.sentiment_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True,
)

# Periodic schedules (Celery Beat)
celery_app.conf.beat_schedule = {
    "fetch-stock-data-every-15m": {
        "task": "app.tasks.stock_tasks.fetch_stock_data_periodic",
        "schedule": 15 * 60.0,
    },
    "update-predictions-every-30m": {
        "task": "app.tasks.prediction_tasks.update_predictions_periodic",
        "schedule": 30 * 60.0,
    },
    "compute-sentiment-every-20m": {
        "task": "app.tasks.sentiment_tasks.compute_sentiment_periodic",
        "schedule": 20 * 60.0,
    },
}

