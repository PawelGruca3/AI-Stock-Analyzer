from __future__ import annotations

import hashlib

import torch

from .base import PriceSeriesSource


class PlaceholderPriceSeriesSource(PriceSeriesSource):
    """
    Deterministic synthetic close series for development/training demos.
    """

    name = "placeholder"

    async def get_close_series(self, symbol: str, *, length: int) -> torch.Tensor:
        length = max(64, min(int(length), 5000))
        symbol = symbol.upper().strip()
        seed = int.from_bytes(hashlib.sha256(symbol.encode()).digest()[:8], "big")
        g = torch.Generator(device="cpu").manual_seed(seed)

        # Create a smooth-ish random walk with drift
        drift = (seed % 50 - 25) / 10_000.0
        noise = torch.randn(length, generator=g) * 0.01
        rets = drift + noise
        close = 100.0 * torch.exp(torch.cumsum(rets, dim=0))
        return close.clamp_min(1.0)

