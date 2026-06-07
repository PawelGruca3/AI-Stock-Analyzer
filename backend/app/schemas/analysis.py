from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


Interval = Literal["1d", "1wk", "1mo"]


class StockAnalysisRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=16, examples=["AAPL"])
    interval: Interval = "1d"
    horizonDays: int = Field(ge=1, le=365, examples=[14])


class StockSignals(BaseModel):
    score: float = Field(ge=-1.0, le=1.0)
    label: Literal["bearish", "neutral", "bullish"]
    confidence: float = Field(ge=0.0, le=1.0)


class StockAnalysisResponse(BaseModel):
    symbol: str
    interval: Interval
    horizonDays: int
    generatedAt: str
    signals: StockSignals
    explanation: str

    @staticmethod
    def iso_now() -> str:
        return datetime.now(timezone.utc).isoformat()

