from __future__ import annotations

from abc import ABC, abstractmethod

import torch


class PriceSeriesSource(ABC):
    name: str

    @abstractmethod
    async def get_close_series(self, symbol: str, *, length: int) -> torch.Tensor:
        """
        Return close prices as a 1D tensor of shape (T,).
        """
        raise NotImplementedError

