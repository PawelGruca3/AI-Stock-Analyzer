from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class FeatureImportance(BaseModel):
    feature: str
    importance: float = Field(ge=0.0, le=1.0)
    raw_shap: float


class StockExplainResponse(BaseModel):
    symbol: str
    model_used: str
    lookback: int
    feature_importance: list[FeatureImportance]
    explanation: dict
    generated_at: datetime
