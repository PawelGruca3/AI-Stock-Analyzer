from __future__ import annotations

import logging

import httpx

from app.core.config import settings
from app.schemas.analysis import StockAnalysisRequest


logger = logging.getLogger("app.ai_client")


class AiServiceError(RuntimeError):
    pass


async def analyze_via_ai_service(req: StockAnalysisRequest) -> dict:
    url = f"{str(settings.ai_service_url).rstrip('/')}/analyze"
    timeout = httpx.Timeout(settings.request_timeout_s)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            res = await client.post(url, json=req.model_dump())
        except httpx.RequestError as e:
            logger.warning("ai_service_request_failed", extra={"path": "/analyze"})
            raise AiServiceError(f"AI service request failed: {e}") from e

    if res.status_code >= 400:
        raise AiServiceError(f"AI service error {res.status_code}: {res.text}")
    return res.json()


async def fetch_price_prediction(symbol: str, *, lookback: int = 30) -> dict:
    url = f"{str(settings.ai_service_url).rstrip('/')}/predict/{symbol.upper()}"
    timeout = httpx.Timeout(settings.request_timeout_s)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            res = await client.get(url, params={"lookback": lookback})
        except httpx.RequestError as e:
            logger.warning("ai_service_predict_failed", extra={"path": "/predict"})
            raise AiServiceError(f"AI service request failed: {e}") from e

    if res.status_code >= 400:
        raise AiServiceError(f"AI service error {res.status_code}: {res.text}")
    return res.json()


async def fetch_price_explanation(symbol: str, *, lookback: int = 30) -> dict:
    url = f"{str(settings.ai_service_url).rstrip('/')}/explain/{symbol.upper()}"
    # SHAP is CPU-heavy; allow a longer timeout than standard inference.
    timeout = httpx.Timeout(max(settings.request_timeout_s, 120.0))
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            res = await client.get(url, params={"lookback": lookback})
        except httpx.RequestError as e:
            logger.warning("ai_service_explain_failed", extra={"path": "/explain"})
            raise AiServiceError(f"AI service request failed: {e}") from e

    if res.status_code >= 400:
        raise AiServiceError(f"AI service error {res.status_code}: {res.text}")
    return res.json()

