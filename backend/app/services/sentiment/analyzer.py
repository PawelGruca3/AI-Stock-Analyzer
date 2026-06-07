from __future__ import annotations

import logging
import threading
from abc import ABC, abstractmethod

from app.core.config import settings

from .types import TextSentiment

logger = logging.getLogger("app.sentiment.analyzer")


def _label_from_score(score: float) -> str:
    if score > 0.15:
        return "bullish"
    if score < -0.15:
        return "bearish"
    return "neutral"


class SentimentAnalyzer(ABC):
    name: str

    @abstractmethod
    def analyze_text(self, text: str) -> TextSentiment:
        raise NotImplementedError


class FinBertSentimentAnalyzer(SentimentAnalyzer):
    """
    FinBERT (ProsusAI/finbert) for financial text sentiment.
    Lazy-loaded singleton to avoid reloading weights per request.
    """

    name = "finbert"
    _lock = threading.Lock()
    _instance: "FinBertSentimentAnalyzer | None" = None

    def __init__(self) -> None:
        self._tokenizer = None
        self._model = None
        self._id2label: dict[int, str] = {}
        self._loaded = False

    @classmethod
    def instance(cls) -> "FinBertSentimentAnalyzer":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def _ensure_loaded(self) -> None:
        if self._loaded:
            return
        with self._lock:
            if self._loaded:
                return
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer

            logger.info("loading_finbert", extra={"model": settings.sentiment_model_name})
            self._tokenizer = AutoTokenizer.from_pretrained(settings.sentiment_model_name)
            self._model = AutoModelForSequenceClassification.from_pretrained(settings.sentiment_model_name)
            self._model.to(settings.sentiment_device)
            self._model.eval()
            self._id2label = {int(k): v.lower() for k, v in self._model.config.id2label.items()}
            self._loaded = True

    def analyze_text(self, text: str) -> TextSentiment:
        import torch

        self._ensure_loaded()
        assert self._tokenizer is not None and self._model is not None

        text = text.strip()
        if not text:
            return TextSentiment(score=0.0, label="neutral", positive=0.0, negative=0.0, neutral=1.0, magnitude=0.0)

        inputs = self._tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=settings.sentiment_max_tokens,
        )
        inputs = {k: v.to(settings.sentiment_device) for k, v in inputs.items()}

        with torch.inference_mode():
            logits = self._model(**inputs).logits
            probs = torch.softmax(logits, dim=-1).squeeze(0).cpu().tolist()

        label_probs = {self._id2label[i]: float(probs[i]) for i in range(len(probs))}
        positive = label_probs.get("positive", 0.0)
        negative = label_probs.get("negative", 0.0)
        neutral = label_probs.get("neutral", 0.0)

        score = positive - negative
        magnitude = max(positive, negative, neutral)
        label = _label_from_score(score)
        return TextSentiment(
            score=float(max(-1.0, min(1.0, score))),
            label=label,
            positive=positive,
            negative=negative,
            neutral=neutral,
            magnitude=float(magnitude),
        )


class HeuristicSentimentAnalyzer(SentimentAnalyzer):
    """Lightweight fallback when FinBERT is disabled or unavailable."""

    name = "heuristic"

    _POS = ("beat", "upgrade", "growth", "strong", "raised", "bullish", "surge", "profit")
    _NEG = ("miss", "downgrade", "weak", "lawsuit", "fraud", "layoff", "bearish", "decline", "scrutiny")

    def analyze_text(self, text: str) -> TextSentiment:
        t = text.lower()
        pos = sum(1 for w in self._POS if w in t)
        neg = sum(1 for w in self._NEG if w in t)
        total = pos + neg
        if total == 0:
            return TextSentiment(score=0.0, label="neutral", positive=0.33, negative=0.33, neutral=0.34, magnitude=0.34)
        score = (pos - neg) / total
        score = float(max(-1.0, min(1.0, score)))
        label = _label_from_score(score)
        positive = max(0.0, score)
        negative = max(0.0, -score)
        neutral = max(0.0, 1.0 - positive - negative)
        return TextSentiment(
            score=score,
            label=label,
            positive=positive,
            negative=negative,
            neutral=neutral,
            magnitude=max(positive, negative, neutral),
        )


def get_analyzer() -> SentimentAnalyzer:
    if settings.sentiment_use_finbert:
        try:
            return FinBertSentimentAnalyzer.instance()
        except Exception as e:
            logger.warning("finbert_unavailable_fallback", extra={"error": str(e)})
    return HeuristicSentimentAnalyzer()
