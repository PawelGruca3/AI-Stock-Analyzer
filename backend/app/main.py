from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import configure_logging
from app.core.middleware import RequestLoggingMiddleware
from app.routes.analysis import router as analysis_router
from app.routes.health import router as health_router
from app.routes.stocks import router as stocks_router


def create_app() -> FastAPI:
    configure_logging(settings.log_level)
    app = FastAPI(title="StockAI Backend", version="0.1.0")

    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(analysis_router)
    app.include_router(stocks_router)
    return app


app = create_app()

