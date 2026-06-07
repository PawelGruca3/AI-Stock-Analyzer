from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Interval = Literal["1d", "1wk", "1mo"]


class Candle(BaseModel):
    t: datetime = Field(description="Candle timestamp (UTC)")
    o: float = Field(description="Open")
    h: float = Field(description="High")
    l: float = Field(description="Low")
    c: float = Field(description="Close")
    v: float = Field(description="Volume")


class StockHistoryResponse(BaseModel):
    symbol: str
    interval: Interval
    candles: list[Candle]
    source: str

