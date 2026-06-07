from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable

from .provider import Interval, RawCandle


@dataclass(frozen=True)
class StoredHistory:
    symbol: str
    interval: Interval
    candles: list[RawCandle]
    fetched_at: datetime
    source: str


class InMemoryStockHistoryRepository:
    """
    Minimal storage layer for normalized candles.
    Swap with Redis/Postgres/Timescale later without touching routes.
    """

    def __init__(self, ttl: timedelta = timedelta(minutes=5)) -> None:
        self._ttl = ttl
        self._lock = threading.Lock()
        self._data: dict[tuple[str, Interval], StoredHistory] = {}

    def get(self, symbol: str, interval: Interval, now: datetime) -> StoredHistory | None:
        key = (symbol.upper(), interval)
        with self._lock:
            item = self._data.get(key)
            if not item:
                return None
            if now - item.fetched_at > self._ttl:
                self._data.pop(key, None)
                return None
            return item

    def put(
        self,
        *,
        symbol: str,
        interval: Interval,
        candles: Iterable[RawCandle],
        fetched_at: datetime,
        source: str,
    ) -> StoredHistory:
        key = (symbol.upper(), interval)
        item = StoredHistory(symbol=key[0], interval=interval, candles=list(candles), fetched_at=fetched_at, source=source)
        with self._lock:
            self._data[key] = item
        return item

