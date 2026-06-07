from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Literal


Interval = Literal["1d", "1wk", "1mo"]


@dataclass(frozen=True)
class RawCandle:
    t: datetime
    o: float
    h: float
    l: float
    c: float
    v: float


class StockDataProvider(ABC):
    """
    Interface for historical market data providers.
    Swap this with a real implementation (Polygon, TwelveData, Alpaca, etc.)
    without changing routes/services.
    """

    name: str

    @abstractmethod
    async def fetch_history(self, symbol: str, interval: Interval, limit: int) -> list[RawCandle]:
        raise NotImplementedError

