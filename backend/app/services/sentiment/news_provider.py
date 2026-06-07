from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta

from .types import NewsArticle


class NewsProvider(ABC):
    name: str

    @abstractmethod
    async def fetch_articles(self, symbol: str, *, limit: int = 10) -> list[NewsArticle]:
        raise NotImplementedError


class PlaceholderNewsProvider(NewsProvider):
    """
    Placeholder headlines for development. Swap with NewsAPI, Benzinga, etc.
    """

    name = "placeholder"

    async def fetch_articles(self, symbol: str, *, limit: int = 10) -> list[NewsArticle]:
        symbol = symbol.upper().strip()
        now = datetime.now(UTC)
        templates = [
            (
                f"{symbol} beats quarterly earnings expectations",
                f"Shares of {symbol} rose after the company reported stronger-than-expected revenue "
                f"and raised full-year guidance, citing robust demand.",
            ),
            (
                f"Analysts upgrade {symbol} citing growth outlook",
                f"Wall Street analysts turned more bullish on {symbol}, highlighting margin expansion "
                f"and improving free cash flow trends.",
            ),
            (
                f"{symbol} faces regulatory scrutiny over pricing",
                f"Regulators opened a review into {symbol}'s pricing practices, creating uncertainty "
                f"for investors amid potential fines.",
            ),
            (
                f"{symbol} announces layoffs amid cost-cutting plan",
                f"{symbol} said it would reduce headcount to improve efficiency, a move that weighed "
                f"on sentiment despite expected savings.",
            ),
            (
                f"{symbol} launches new product line",
                f"{symbol} unveiled a new product portfolio targeting enterprise customers, with management "
                f"calling it a multi-year growth driver.",
            ),
        ]
        articles: list[NewsArticle] = []
        for i, (headline, text) in enumerate(templates[:limit]):
            articles.append(
                NewsArticle(
                    headline=headline,
                    text=text,
                    published_at=now - timedelta(hours=i * 6),
                )
            )
        return articles
