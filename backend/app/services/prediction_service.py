from __future__ import annotations

import logging
from datetime import UTC, datetime

from app.schemas.predict import ModelPredictionComponent, StockPredictResponse
from app.services.ai_client import AiServiceError, fetch_price_prediction
from app.services.stock_data.service import StockDataService


logger = logging.getLogger("app.prediction")


class PredictionService:
    """
    Combines market history (current price) with ai-service LSTM+Transformer ensemble.
    """

    def __init__(self) -> None:
        self._history = StockDataService()

    async def predict(self, symbol: str, *, lookback: int = 30) -> StockPredictResponse:
        symbol = symbol.upper().strip()

        # Ensure symbol resolves in our data layer (validates + warms cache)
        history = await self._history.get_history(symbol, interval="1d", limit=max(lookback + 1, 2))
        current_from_history = float(history.candles[-1].c) if history.candles else 0.0

        try:
            ai = await fetch_price_prediction(symbol, lookback=lookback)
        except AiServiceError as e:
            logger.warning("ai_predict_failed", extra={"symbol": symbol})
            raise e

        # Prefer ai-service current price; fall back to history close
        current_price = float(ai.get("current_price", current_from_history))

        components = [
            ModelPredictionComponent(
                model=c["model"],
                predicted_price=float(c["predicted_price"]),
                log_return=float(c["log_return"]),
                confidence=float(c["confidence"]),
            )
            for c in ai.get("components", [])
        ]

        generated_at = ai.get("generated_at")
        if isinstance(generated_at, str):
            generated_at = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        elif not isinstance(generated_at, datetime):
            generated_at = datetime.now(UTC)

        return StockPredictResponse(
            symbol=symbol,
            current_price=current_price,
            predicted_price=float(ai["predicted_price"]),
            confidence=float(ai["confidence"]),
            model_used=str(ai["model_used"]),
            components=components,
            generated_at=generated_at,
        )
