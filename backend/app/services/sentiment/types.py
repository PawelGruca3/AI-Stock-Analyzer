from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class NewsArticle:
    headline: str
    text: str
    published_at: datetime | None = None


@dataclass(frozen=True)
class TextSentiment:
    score: float
    label: str
    positive: float
    negative: float
    neutral: float
    magnitude: float
