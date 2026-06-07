from __future__ import annotations

import logging

from app.core.celery_app import celery_app
from app.services.stock_data.service import StockDataService


logger = logging.getLogger("app.tasks.stock")

_stock_service = StockDataService()

# In production, you would likely store a watchlist in DB and iterate over it.
DEFAULT_WATCHLIST = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]


@celery_app.task(name="app.tasks.stock_tasks.fetch_stock_data")
def fetch_stock_data(symbol: str, interval: str = "1d", limit: int = 180) -> dict:
    """
    Fetch and normalize stock history for one symbol.
    Placeholder provider currently generates deterministic synthetic data.
    """
    logger.info("fetch_stock_data", extra={"symbol": symbol, "interval": interval, "limit": limit})

    # Celery tasks are sync by default; StockDataService is async.
    # For now we use asyncio.run locally inside the task.
    import asyncio

    async def _run():
        history = await _stock_service.get_history(symbol=symbol, interval=interval, limit=limit)  # type: ignore[arg-type]
        return {
            "symbol": history.symbol,
            "interval": history.interval,
            "candles": len(history.candles),
            "source": history.source,
        }

    return asyncio.run(_run())


@celery_app.task(name="app.tasks.stock_tasks.fetch_stock_data_periodic")
def fetch_stock_data_periodic() -> dict:
    """
    Periodic job: refresh watchlist symbols.
    """
    results = []
    for sym in DEFAULT_WATCHLIST:
        results.append(fetch_stock_data.delay(sym).id)
    return {"enqueued": len(results), "task_ids": results}

