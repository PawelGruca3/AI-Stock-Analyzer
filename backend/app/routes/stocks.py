from fastapi import APIRouter, HTTPException, Query

from app.core.config import settings
from app.schemas.explain import StockExplainResponse
from app.schemas.predict import StockPredictResponse
from app.schemas.sentiment import StockSentimentResponse
from app.schemas.stocks import Interval, StockHistoryResponse
from app.services.ai_client import AiServiceError
from app.services.explain_service import ExplainService
from app.services.prediction_service import PredictionService
from app.services.sentiment.pipeline import SentimentPipeline
from app.services.stock_data.service import StockDataService


router = APIRouter(prefix="/stocks", tags=["stocks"])

_service = StockDataService()
_sentiment = SentimentPipeline()
_prediction = PredictionService()
_explain = ExplainService()


@router.get("/{symbol}/history", response_model=StockHistoryResponse)
async def get_history(
    symbol: str,
    interval: Interval = Query(default="1d"),
    limit: int = Query(default=180, ge=1, le=1000),
) -> StockHistoryResponse:
    try:
        history = await _service.get_history(symbol=symbol, interval=interval, limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Stock history fetch failed: {e}") from e

    return StockHistoryResponse(
        symbol=history.symbol,
        interval=history.interval,
        candles=StockDataService.to_schema(history),
        source=history.source,
    )


@router.get("/{symbol}/sentiment", response_model=StockSentimentResponse)
async def get_sentiment(
    symbol: str,
    limit: int = Query(default=None, ge=1, le=50, description="Max news articles to analyze"),
) -> StockSentimentResponse:
    article_limit = limit or settings.sentiment_article_limit
    try:
        return await _sentiment.analyze_symbol(symbol, article_limit=article_limit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Sentiment analysis failed: {e}") from e


@router.get("/{symbol}/predict", response_model=StockPredictResponse)
async def get_predict(
    symbol: str,
    lookback: int = Query(default=30, ge=5, le=120, description="Sequence window for LSTM/Transformer"),
) -> StockPredictResponse:
    try:
        return await _prediction.predict(symbol, lookback=lookback)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except AiServiceError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Price prediction failed: {e}") from e


@router.get("/{symbol}/explain", response_model=StockExplainResponse)
async def get_explain(
    symbol: str,
    lookback: int = Query(default=30, ge=5, le=120, description="Sequence window used for SHAP"),
) -> StockExplainResponse:
    try:
        return await _explain.explain(symbol, lookback=lookback)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except AiServiceError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Model explanation failed: {e}") from e

