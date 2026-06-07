from fastapi import APIRouter, HTTPException

from app.schemas.analysis import StockAnalysisRequest, StockAnalysisResponse
from app.services.ai_client import AiServiceError, analyze_via_ai_service


router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=StockAnalysisResponse)
async def analyze(req: StockAnalysisRequest) -> StockAnalysisResponse:
    try:
        ai = await analyze_via_ai_service(req)
    except AiServiceError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    return StockAnalysisResponse(
        symbol=req.symbol,
        interval=req.interval,
        horizonDays=req.horizonDays,
        generatedAt=StockAnalysisResponse.iso_now(),
        signals=ai["signals"],
        explanation=ai["explanation"],
    )

