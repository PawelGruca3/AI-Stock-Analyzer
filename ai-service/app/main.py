from fastapi import FastAPI
import torch

from .model import model
from .predictor_service import predictor_service
from .schemas import (
    ExperimentCompareResponse,
    HealthResponse,
    ModelComparisonEntry,
    ModelMetricsSummary,
    PricePredictResponse,
    StockExplainResponse,
    StockAnalysisRequest,
    StockAnalysisResult,
    StockSignals,
)
from .settings import settings

app = FastAPI(title="StockAI AI Service", version="0.1.0")


@app.get("/healthz", response_model=HealthResponse)
async def healthz() -> HealthResponse:
    return HealthResponse(service=settings.service_name)


@app.post("/analyze", response_model=StockAnalysisResult)
async def analyze(req: StockAnalysisRequest) -> StockAnalysisResult:
    score: float
    try:
        next_lr = await predictor_service.predict_next_log_return(req.symbol.upper(), lookback=30)
        score = float(torch.tanh(torch.tensor(next_lr * 50.0)).item())
    except Exception:
        score = model.predict(req.symbol.upper(), req.interval, req.horizonDays)
    abs_score = abs(score)
    label = "neutral"
    if score > 0.2:
        label = "bullish"
    elif score < -0.2:
        label = "bearish"

    confidence = min(1.0, 0.55 + abs_score * 0.45)
    explanation = (
        f"Signal from the active checkpoint model (LSTM or Transformer) when trained; "
        f"otherwise fallback scaffold. symbol={req.symbol.upper()}, interval={req.interval}, "
        f"horizonDays={req.horizonDays}."
    )
    return StockAnalysisResult(
        signals=StockSignals(score=score, label=label, confidence=confidence),
        explanation=explanation,
    )


@app.get("/explain/{symbol}", response_model=StockExplainResponse)
async def explain_price(symbol: str, lookback: int = 30) -> StockExplainResponse:
    """
    SHAP-based explainability for LSTM + Transformer ensemble predictions.
    """
    return await predictor_service.explain_price_ensemble(symbol, lookback=lookback)


@app.get("/predict/{symbol}", response_model=PricePredictResponse)
async def predict_price(symbol: str, lookback: int = 30) -> PricePredictResponse:
    """
    Ensemble next-step price prediction using LSTM + Transformer log-return forecasts.
    """
    return await predictor_service.predict_price_ensemble(symbol, lookback=lookback)


@app.post("/train/lstm")
async def train_lstm(symbol: str = "AAPL", epochs: int = 10) -> dict:
    return await predictor_service.train_and_save(symbol, epochs=epochs, model_type="lstm")


@app.post("/train/transformer")
async def train_transformer(symbol: str = "AAPL", epochs: int = 10) -> dict:
    return await predictor_service.train_and_save(symbol, epochs=epochs, model_type="transformer")


@app.post("/experiments/compare", response_model=ExperimentCompareResponse)
async def compare_models(
    symbol: str = "AAPL",
    epochs: int = 10,
    lookback: int = 30,
    seed: int = 42,
) -> ExperimentCompareResponse:
    """
    Train LSTM and Transformer on the same data split and compare loss/accuracy metrics.
    """
    raw = await predictor_service.compare_models(
        symbol, epochs=epochs, lookback=lookback, seed=seed
    )
    summary = raw["comparison"]["summary"]

    def _entry(name: str) -> ModelComparisonEntry:
        m = summary[name]
        return ModelComparisonEntry(
            model_type=name,
            metrics=ModelMetricsSummary(
                val_loss=m["val_loss"],
                mae=m["mae"],
                rmse=m["rmse"],
                directional_accuracy=m["directional_accuracy"],
            ),
        )

    return ExperimentCompareResponse(
        symbol=raw["symbol"],
        lookback=raw["lookback"],
        epochs=raw["epochs"],
        seed=raw["seed"],
        winner=raw["winner"],
        lstm=_entry("lstm"),
        transformer=_entry("transformer"),
        summary=raw["comparison"],
    )
