from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

from .provider import Interval, RawCandle, StockDataProvider


class PlaceholderStockDataProvider(StockDataProvider):
    """
    Deterministic synthetic candles for development.
    Behaves like a network provider, but generates data locally.
    """

    name = "placeholder"

    async def fetch_history(self, symbol: str, interval: Interval, limit: int) -> list[RawCandle]:
        limit = max(1, min(limit, 1000))
        symbol = symbol.upper().strip()

        step = {"1d": timedelta(days=1), "1wk": timedelta(days=7), "1mo": timedelta(days=30)}[interval]
        now = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)

        seed = int.from_bytes(hashlib.sha256(f"{symbol}:{interval}".encode()).digest()[:8], "big")

        candles: list[RawCandle] = []
        base = 100.0 + (seed % 2000) / 10.0
        price = base

        # newest-first generation; normalized later
        for i in range(limit):
            t = now - step * i
            drift = (((seed >> (i % 16)) & 0xFF) - 128) / 512.0
            noise = (((seed >> ((i + 7) % 16)) & 0xFF) - 128) / 1024.0
            ret = drift + noise
            close = max(1.0, price * (1.0 + ret / 100.0))
            open_ = price
            high = max(open_, close) * (1.0 + abs(noise) / 50.0)
            low = min(open_, close) * (1.0 - abs(noise) / 50.0)
            vol = float(1_000_000 + ((seed + i * 1337) % 2_000_000))
            candles.append(RawCandle(t=t, o=float(open_), h=float(high), l=float(low), c=float(close), v=vol))
            price = close

        return candles

