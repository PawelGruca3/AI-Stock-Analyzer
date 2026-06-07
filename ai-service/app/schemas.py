from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Interval = Literal["1d", "1wk", "1mo"]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str


class StockAnalysisRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=16, examples=["AAPL"])
    interval: Interval = "1d"
    horizonDays: int = Field(ge=1, le=365, examples=[14])


class StockSignals(BaseModel):
    score: float = Field(ge=-1.0, le=1.0)
    label: Literal["bearish", "neutral", "bullish"]
    confidence: float = Field(ge=0.0, le=1.0)


class StockAnalysisResult(BaseModel):
    signals: StockSignals
    explanation: str


class ModelMetricsSummary(BaseModel):
    val_loss: float
    mae: float
    rmse: float
    directional_accuracy: float


class ModelComparisonEntry(BaseModel):
    model_type: str
    metrics: ModelMetricsSummary


class ExperimentCompareResponse(BaseModel):
    symbol: str
    lookback: int
    epochs: int
    seed: int
    winner: str
    lstm: ModelComparisonEntry
    transformer: ModelComparisonEntry
    summary: dict


class ModelPredictionComponent(BaseModel):
    model: Literal["lstm", "transformer"]
    predicted_price: float
    log_return: float
    confidence: float


class PricePredictResponse(BaseModel):
    symbol: str
    current_price: float
    predicted_price: float
    confidence: float
    model_used: str
    components: list[ModelPredictionComponent]
    generated_at: datetime


class FeatureImportance(BaseModel):
    feature: str
    importance: float = Field(ge=0.0, le=1.0, description="Normalized importance (sums ~1)")
    raw_shap: float = Field(description="Mean |SHAP| across models")


class ModelShapExplanation(BaseModel):
    model: Literal["lstm", "transformer"]
    base_value: float
    predicted_value: float
    shap_values: list[float]
    feature_names: list[str]


class StockExplainResponse(BaseModel):
    symbol: str
    model_used: str
    lookback: int
    feature_importance: list[FeatureImportance]
    explanation: dict
    generated_at: datetime
