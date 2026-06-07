from __future__ import annotations

import asyncio
import logging

from app.core.celery_app import celery_app
from app.services.sentiment.pipeline import SentimentPipeline


logger = logging.getLogger("app.tasks.sentiment")

_pipeline = SentimentPipeline()


@celery_app.task(name="app.tasks.sentiment_tasks.compute_sentiment")
def compute_sentiment(symbol: str) -> dict:
    """Run FinBERT sentiment pipeline for a symbol."""
    logger.info("compute_sentiment", extra={"symbol": symbol})
    result = asyncio.run(_pipeline.analyze_symbol(symbol))
    return result.model_dump(mode="json")


@celery_app.task(name="app.tasks.sentiment_tasks.compute_sentiment_periodic")
def compute_sentiment_periodic() -> dict:
    watchlist = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
    ids = [compute_sentiment.delay(sym).id for sym in watchlist]
    return {"enqueued": len(ids), "task_ids": ids}
