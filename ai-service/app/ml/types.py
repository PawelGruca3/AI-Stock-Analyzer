from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Metrics:
    """Regression metrics on the validation split."""

    mae: float
    rmse: float
    val_loss: float
    directional_accuracy: float  # fraction of correct up/down sign predictions


@dataclass(frozen=True)
class EpochMetrics:
    epoch: int
    train_loss: float
    val_loss: float
    val_mae: float
    val_directional_accuracy: float


@dataclass(frozen=True)
class ModelExperimentResult:
    model_type: str
    metrics: Metrics
    history: list[EpochMetrics]
    model_path: str | None = None


@dataclass(frozen=True)
class ComparisonResult:
    symbol: str
    lookback: int
    epochs: int
    seed: int
    lstm: ModelExperimentResult
    transformer: ModelExperimentResult
    winner: str  # "lstm" | "transformer" | "tie" by val_loss
