from __future__ import annotations

import re
from datetime import UTC, datetime

from app.schemas.stocks import Candle

from .placeholder_provider import PlaceholderStockDataProvider
from .provider import Interval, RawCandle, StockDataProvider
from .repository import InMemoryStockHistoryRepository, StoredHistory


_SYMBOL_RE = re.compile(r"^[A-Z0-9.\-_]{1,16}$")


def normalize_candles(candles: list[RawCandle]) -> list[RawCandle]:
    """
    Normalization:
    - ensure UTC-aware timestamps
    - enforce OHLC bounds (h >= max(o,c), l <= min(o,c))
    - sort ascending by time and deduplicate by timestamp
    """
    by_ts: dict[datetime, RawCandle] = {}
    for c in candles:
        t = c.t
        if t.tzinfo is None:
            t = t.replace(tzinfo=UTC)
        o, h, l, close, v = float(c.o), float(c.h), float(c.l), float(c.c), float(c.v)
        hi = max(h, o, close)
        lo = min(l, o, close)
        by_ts[t] = RawCandle(t=t, o=o, h=hi, l=lo, c=close, v=v)
    return [by_ts[t] for t in sorted(by_ts.keys())]


class StockDataService:
    def __init__(
        self,
        *,
        provider: StockDataProvider | None = None,
        repo: InMemoryStockHistoryRepository | None = None,
    ) -> None:
        self._provider = provider or PlaceholderStockDataProvider()
        self._repo = repo or InMemoryStockHistoryRepository()

    @property
    def provider_name(self) -> str:
        return self._provider.name

    async def get_history(self, symbol: str, interval: Interval, limit: int) -> StoredHistory:
        symbol = symbol.upper().strip()
        if not _SYMBOL_RE.match(symbol):
            raise ValueError("Invalid symbol format")
        limit = max(1, min(int(limit), 1000))

        now = datetime.now(UTC)
        cached = self._repo.get(symbol, interval, now)
        if cached:
            # Return sliced history (store can be larger than requested)
            if len(cached.candles) > limit:
                return StoredHistory(
                    symbol=cached.symbol,
                    interval=cached.interval,
                    candles=cached.candles[-limit:],
                    fetched_at=cached.fetched_at,
                    source=cached.source,
                )
            return cached

        raw = await self._provider.fetch_history(symbol, interval, limit)
        normalized = normalize_candles(raw)
        # Ensure we keep at most limit newest candles after sorting
        normalized = normalized[-limit:]
        return self._repo.put(
            symbol=symbol,
            interval=interval,
            candles=normalized,
            fetched_at=now,
            source=self._provider.name,
        )

    @staticmethod
    def to_schema(history: StoredHistory) -> list[Candle]:
        return [Candle(t=c.t, o=c.o, h=c.h, l=c.l, c=c.c, v=c.v) for c in history.candles]

