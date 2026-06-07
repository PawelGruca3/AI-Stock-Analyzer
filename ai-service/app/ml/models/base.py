from __future__ import annotations

from typing import Any, Protocol

import torch


class TimeSeriesPredictor(Protocol):
    """Contract for interchangeable sequence models."""

    cfg: Any

    def forward(self, x: torch.Tensor) -> torch.Tensor: ...

    def save(self, path: str, *, scaler_state: dict | None = None, model_type: str) -> None: ...

    @staticmethod
    def load(path: str, *, map_location: str | torch.device = "cpu") -> tuple[Any, dict]: ...


def align_predictions(yhat: torch.Tensor, y: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    """Normalize model output shape to match target (scalar next-step)."""
    if yhat.ndim == 2 and y.ndim == 1:
        yhat = yhat[:, -1]
    elif yhat.ndim == 2 and y.ndim == 2 and yhat.shape == y.shape:
        pass
    return yhat, y
