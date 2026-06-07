from __future__ import annotations

from dataclasses import dataclass

import torch
from torch.utils.data import Dataset


@dataclass(frozen=True)
class WindowConfig:
    lookback: int = 30
    horizon: int = 1  # predict next step by default


class WindowedTimeSeriesDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    """
    Creates (X, y) pairs from a multivariate series.
    series: (T, F)
    X: (lookback, F)
    y: (horizon, F_out) or (F_out,) for horizon=1
    """

    def __init__(self, series: torch.Tensor, *, config: WindowConfig, target_dim: int = 0):
        self.series = series.float()
        self.cfg = config
        self.target_dim = int(target_dim)

        if self.series.ndim != 2:
            raise ValueError("series must be 2D (T, F)")
        if self.cfg.lookback < 2:
            raise ValueError("lookback must be >= 2")
        if self.cfg.horizon < 1:
            raise ValueError("horizon must be >= 1")

        self._max_start = self.series.shape[0] - self.cfg.lookback - self.cfg.horizon + 1
        if self._max_start <= 0:
            raise ValueError("series too short for lookback/horizon")

    def __len__(self) -> int:
        return self._max_start

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        i = int(idx)
        x = self.series[i : i + self.cfg.lookback]
        y_slice = self.series[i + self.cfg.lookback : i + self.cfg.lookback + self.cfg.horizon, self.target_dim]
        y = y_slice if self.cfg.horizon > 1 else y_slice[-1]
        return x, y

