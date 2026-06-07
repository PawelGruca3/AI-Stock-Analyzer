from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=False)

    interval: Mapped[str] = mapped_column(String(8), nullable=False)  # 1d/1wk/1mo
    t: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    o: Mapped[float] = mapped_column(Float, nullable=False)
    h: Mapped[float] = mapped_column(Float, nullable=False)
    l: Mapped[float] = mapped_column(Float, nullable=False)
    c: Mapped[float] = mapped_column(Float, nullable=False)
    v: Mapped[float] = mapped_column(Float, nullable=False)

    stock: Mapped["Stock"] = relationship(back_populates="price_history")

    __table_args__ = (Index("ix_price_history_stock_interval_t", "stock_id", "interval", "t", unique=True),)


from .stock import Stock  # noqa: E402

