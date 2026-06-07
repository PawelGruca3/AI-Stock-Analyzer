from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


SentimentLabel = Literal["bearish", "neutral", "bullish"]


class ArticleSentiment(BaseModel):
    headline: str
    score: float = Field(ge=-1.0, le=1.0, description="positive_prob - negative_prob")
    label: SentimentLabel
    positive: float = Field(ge=0.0, le=1.0)
    negative: float = Field(ge=0.0, le=1.0)
    neutral: float = Field(ge=0.0, le=1.0)
    published_at: datetime | None = None


class StockSentimentResponse(BaseModel):
    symbol: str
    score: float = Field(ge=-1.0, le=1.0)
    magnitude: float = Field(ge=0.0, le=1.0, description="Aggregate confidence strength")
    label: SentimentLabel
    article_count: int
    articles: list[ArticleSentiment]
    model: str
    news_source: str
    generated_at: datetime
