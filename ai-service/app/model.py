from __future__ import annotations

import hashlib

import torch


class TinySignalModel(torch.nn.Module):
    """
    Small deterministic model scaffold.
    This is intentionally simple but demonstrates a PyTorch-backed inference path.
    """

    def __init__(self) -> None:
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Linear(8, 16),
            torch.nn.Tanh(),
            torch.nn.Linear(16, 1),
            torch.nn.Tanh(),
        )
        self.eval()

    @torch.inference_mode()
    def predict(self, symbol: str, interval: str, horizon_days: int) -> float:
        seed = int.from_bytes(hashlib.sha256(f"{symbol}:{interval}:{horizon_days}".encode()).digest()[:8], "big")
        g = torch.Generator(device="cpu").manual_seed(seed)
        x = torch.randn((1, 8), generator=g, device="cpu")
        y = self.net(x).squeeze().item()
        return float(max(-1.0, min(1.0, y)))


model = TinySignalModel()

