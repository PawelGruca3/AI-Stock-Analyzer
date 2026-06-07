from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=False)

    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    horizon_days: Mapped[int] = mapped_column(Integer, nullable=False)
    interval: Mapped[str] = mapped_column(String(8), nullable=False)

    score: Mapped[float] = mapped_column(Float, nullable=False)  # -1..1
    confidence: Mapped[float] = mapped_column(Float, nullable=False)  # 0..1
    label: Mapped[str] = mapped_column(String(16), nullable=False)  # bearish/neutral/bullish
    explanation: Mapped[str] = mapped_column(String, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    stock: Mapped["Stock"] = relationship(back_populates="predictions")

    __table_args__ = (Index("ix_predictions_stock_created_at", "stock_id", "created_at"),)


from .stock import Stock  # noqa: E402

