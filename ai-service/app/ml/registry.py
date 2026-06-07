from __future__ import annotations

from typing import Callable, Literal

import torch

from .models.lstm import LstmConfig, LstmPricePredictor
from .models.transformer import TransformerConfig, TransformerPricePredictor

ModelType = Literal["lstm", "transformer"]

_MODEL_BUILDERS: dict[ModelType, Callable[[], torch.nn.Module]] = {
    "lstm": lambda: LstmPricePredictor(LstmConfig(input_size=1, horizon=1)),
    "transformer": lambda: TransformerPricePredictor(TransformerConfig(input_size=1, horizon=1)),
}


def build_model(model_type: ModelType) -> torch.nn.Module:
    if model_type not in _MODEL_BUILDERS:
        raise ValueError(f"Unknown model_type: {model_type}")
    return _MODEL_BUILDERS[model_type]()


def load_checkpoint(path: str, *, map_location: str | torch.device = "cpu") -> tuple[torch.nn.Module, dict]:
    payload = torch.load(path, map_location=map_location)
    model_type = payload.get("model_type", "lstm")
    if model_type == "transformer":
        return TransformerPricePredictor.load(path, map_location=map_location)
    return LstmPricePredictor.load(path, map_location=map_location)
