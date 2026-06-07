from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class SentimentScore(Base):
    __tablename__ = "sentiment_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=False)

    source: Mapped[str] = mapped_column(String(64), nullable=False)  # e.g. twitter/news/reddit
    t: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    score: Mapped[float] = mapped_column(Float, nullable=False)  # -1..1
    magnitude: Mapped[float] = mapped_column(Float, nullable=False)  # 0..1

    stock: Mapped["Stock"] = relationship(back_populates="sentiment_scores")

    __table_args__ = (Index("ix_sentiment_stock_source_t", "stock_id", "source", "t", unique=True),)


from .stock import Stock  # noqa: E402

