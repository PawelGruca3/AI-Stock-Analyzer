from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from app.schemas.sentiment import ArticleSentiment, SentimentLabel, StockSentimentResponse

from .analyzer import get_analyzer
from .news_provider import NewsProvider, PlaceholderNewsProvider
from .types import NewsArticle, TextSentiment


def _aggregate(article_scores: list[TextSentiment]) -> tuple[float, float, SentimentLabel]:
    if not article_scores:
        return 0.0, 0.0, "neutral"
    score = sum(a.score for a in article_scores) / len(article_scores)
    magnitude = sum(a.magnitude for a in article_scores) / len(article_scores)
    label: SentimentLabel
    if score > 0.15:
        label = "bullish"
    elif score < -0.15:
        label = "bearish"
    else:
        label = "neutral"
    return float(max(-1.0, min(1.0, score))), float(max(0.0, min(1.0, magnitude))), label


class SentimentPipeline:
    """
    End-to-end sentiment pipeline:
    1) fetch stock-related news
    2) score each article with FinBERT (or fallback)
    3) aggregate into a single symbol sentiment
    """

    def __init__(self, *, news_provider: NewsProvider | None = None) -> None:
        self._news = news_provider or PlaceholderNewsProvider()
        self._analyzer = get_analyzer()

    async def analyze_symbol(self, symbol: str, *, article_limit: int = 10) -> StockSentimentResponse:
        symbol = symbol.upper().strip()
        articles = await self._news.fetch_articles(symbol, limit=article_limit)

        scored = await asyncio.gather(*[self._score_article(a) for a in articles])
        article_models = [self._to_article_schema(a, s) for a, s in zip(articles, scored, strict=True)]
        agg_score, agg_mag, agg_label = _aggregate(scored)

        return StockSentimentResponse(
            symbol=symbol,
            score=agg_score,
            magnitude=agg_mag,
            label=agg_label,
            article_count=len(article_models),
            articles=article_models,
            model=self._analyzer.name,
            news_source=self._news.name,
            generated_at=datetime.now(UTC),
        )

    async def _score_article(self, article: NewsArticle) -> TextSentiment:
        text = f"{article.headline}. {article.text}".strip()
        return await asyncio.to_thread(self._analyzer.analyze_text, text)

    @staticmethod
    def _to_article_schema(article: NewsArticle, sentiment: TextSentiment) -> ArticleSentiment:
        return ArticleSentiment(
            headline=article.headline,
            score=sentiment.score,
            label=sentiment.label,  # type: ignore[arg-type]
            positive=sentiment.positive,
            negative=sentiment.negative,
            neutral=sentiment.neutral,
            published_at=article.published_at,
        )
