from __future__ import annotations

import logging
from datetime import UTC, datetime

from app.schemas.explain import FeatureImportance, StockExplainResponse
from app.services.ai_client import AiServiceError, fetch_price_explanation


logger = logging.getLogger("app.explain")


class ExplainService:
    async def explain(self, symbol: str, *, lookback: int = 30) -> StockExplainResponse:
        symbol = symbol.upper().strip()
        try:
            data = await fetch_price_explanation(symbol, lookback=lookback)
        except AiServiceError:
            logger.warning("explain_failed", extra={"symbol": symbol})
            raise

        generated_at = data.get("generated_at")
        if isinstance(generated_at, str):
            generated_at = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        elif not isinstance(generated_at, datetime):
            generated_at = datetime.now(UTC)

        return StockExplainResponse(
            symbol=symbol,
            model_used=str(data["model_used"]),
            lookback=int(data["lookback"]),
            feature_importance=[FeatureImportance(**row) for row in data["feature_importance"]],
            explanation=data["explanation"],
            generated_at=generated_at,
        )
