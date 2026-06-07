from __future__ import annotations

import logging

from app.core.celery_app import celery_app


logger = logging.getLogger("app.tasks.predictions")


@celery_app.task(name="app.tasks.prediction_tasks.update_predictions")
def update_predictions(symbol: str) -> dict:
    """
    Placeholder: in production this would call ai-service, persist `predictions`,
    and attach metadata (model_name, horizon, interval, etc.).
    """
    logger.info("update_predictions", extra={"symbol": symbol})
    return {"symbol": symbol, "status": "ok"}


@celery_app.task(name="app.tasks.prediction_tasks.update_predictions_periodic")
def update_predictions_periodic() -> dict:
    """
    Periodic job placeholder.
    """
    watchlist = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
    ids = [update_predictions.delay(sym).id for sym in watchlist]
    return {"enqueued": len(ids), "task_ids": ids}

