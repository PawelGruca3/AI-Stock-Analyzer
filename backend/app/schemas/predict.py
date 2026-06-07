from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ModelPredictionComponent(BaseModel):
    model: Literal["lstm", "transformer"]
    predicted_price: float
    log_return: float
    confidence: float


class StockPredictResponse(BaseModel):
    symbol: str
    current_price: float
    predicted_price: float = Field(description="Ensemble predicted next price")
    confidence: float = Field(ge=0.0, le=1.0, description="Ensemble confidence score")
    model_used: str
    components: list[ModelPredictionComponent]
    generated_at: datetime
