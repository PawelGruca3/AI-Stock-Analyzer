"""initial tables

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-30

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "stocks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=True),
        sa.Column("exchange", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_stocks_symbol", "stocks", ["symbol"], unique=True)

    op.create_table(
        "price_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("stock_id", sa.Integer(), sa.ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("interval", sa.String(length=8), nullable=False),
        sa.Column("t", sa.DateTime(timezone=True), nullable=False),
        sa.Column("o", sa.Float(), nullable=False),
        sa.Column("h", sa.Float(), nullable=False),
        sa.Column("l", sa.Float(), nullable=False),
        sa.Column("c", sa.Float(), nullable=False),
        sa.Column("v", sa.Float(), nullable=False),
    )
    op.create_index("ix_price_history_stock_id", "price_history", ["stock_id"], unique=False)
    op.create_index(
        "ix_price_history_stock_interval_t",
        "price_history",
        ["stock_id", "interval", "t"],
        unique=True,
    )

    op.create_table(
        "predictions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("stock_id", sa.Integer(), sa.ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("model_name", sa.String(length=128), nullable=False),
        sa.Column("horizon_days", sa.Integer(), nullable=False),
        sa.Column("interval", sa.String(length=8), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("label", sa.String(length=16), nullable=False),
        sa.Column("explanation", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_predictions_stock_id", "predictions", ["stock_id"], unique=False)
    op.create_index("ix_predictions_stock_created_at", "predictions", ["stock_id", "created_at"], unique=False)

    op.create_table(
        "sentiment_scores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("stock_id", sa.Integer(), sa.ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("t", sa.DateTime(timezone=True), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("magnitude", sa.Float(), nullable=False),
    )
    op.create_index("ix_sentiment_scores_stock_id", "sentiment_scores", ["stock_id"], unique=False)
    op.create_index(
        "ix_sentiment_stock_source_t",
        "sentiment_scores",
        ["stock_id", "source", "t"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_sentiment_stock_source_t", table_name="sentiment_scores")
    op.drop_index("ix_sentiment_scores_stock_id", table_name="sentiment_scores")
    op.drop_table("sentiment_scores")

    op.drop_index("ix_predictions_stock_created_at", table_name="predictions")
    op.drop_index("ix_predictions_stock_id", table_name="predictions")
    op.drop_table("predictions")

    op.drop_index("ix_price_history_stock_interval_t", table_name="price_history")
    op.drop_index("ix_price_history_stock_id", table_name="price_history")
    op.drop_table("price_history")

    op.drop_index("ix_stocks_symbol", table_name="stocks")
    op.drop_table("stocks")

