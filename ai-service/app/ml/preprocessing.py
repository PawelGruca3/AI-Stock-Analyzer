from __future__ import annotations

from dataclasses import dataclass

import torch


@dataclass
class StandardScaler:
    """
    Minimal torch-native standard scaler (mean/std).
    Keeps tensors on CPU by default; move to device as needed.
    """

    mean: torch.Tensor | None = None
    std: torch.Tensor | None = None
    eps: float = 1e-6

    def fit(self, x: torch.Tensor) -> "StandardScaler":
        x = x.detach().float()
        self.mean = x.mean(dim=0, keepdim=True)
        self.std = x.std(dim=0, keepdim=True).clamp_min(self.eps)
        return self

    def transform(self, x: torch.Tensor) -> torch.Tensor:
        if self.mean is None or self.std is None:
            raise RuntimeError("Scaler not fitted")
        return (x.float() - self.mean) / self.std

    def inverse_transform(self, x: torch.Tensor) -> torch.Tensor:
        if self.mean is None or self.std is None:
            raise RuntimeError("Scaler not fitted")
        return x * self.std + self.mean


def close_to_log_returns(close: torch.Tensor) -> torch.Tensor:
    """
    Convert close prices (T,) to log returns (T-1, 1).
    """
    close = close.detach().float().clamp_min(1e-6)
    r = torch.log(close[1:] / close[:-1])
    return r.unsqueeze(-1)

