from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import torch


@dataclass(frozen=True)
class TransformerConfig:
    input_size: int = 1
    d_model: int = 64
    nhead: int = 4
    num_layers: int = 2
    dim_feedforward: int = 128
    dropout: float = 0.1
    horizon: int = 1
    max_len: int = 512


class SinusoidalPositionalEncoding(torch.nn.Module):
    def __init__(self, d_model: int, max_len: int = 512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe.unsqueeze(0))  # (1, max_len, d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (B, T, d_model)
        return x + self.pe[:, : x.size(1), :]


class TransformerPricePredictor(torch.nn.Module):
    model_type: str = "transformer"

    def __init__(self, cfg: TransformerConfig):
        super().__init__()
        self.cfg = cfg
        self.input_proj = torch.nn.Linear(cfg.input_size, cfg.d_model)
        self.pos_encoding = SinusoidalPositionalEncoding(cfg.d_model, cfg.max_len)
        encoder_layer = torch.nn.TransformerEncoderLayer(
            d_model=cfg.d_model,
            nhead=cfg.nhead,
            dim_feedforward=cfg.dim_feedforward,
            dropout=cfg.dropout,
            batch_first=True,
            activation="gelu",
        )
        self.encoder = torch.nn.TransformerEncoder(encoder_layer, num_layers=cfg.num_layers)
        self.head = torch.nn.Sequential(
            torch.nn.LayerNorm(cfg.d_model),
            torch.nn.Linear(cfg.d_model, cfg.horizon),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (B, T, F)
        h = self.input_proj(x)
        h = self.pos_encoding(h)
        h = self.encoder(h)
        last = h[:, -1, :]
        return self.head(last)

    def save(self, path: str, *, scaler_state: dict | None = None, model_type: str | None = None) -> None:
        payload = {
            "model_type": model_type or self.model_type,
            "model": self.state_dict(),
            "config": asdict(self.cfg),
            "scaler": scaler_state or {},
        }
        torch.save(payload, path)

    @staticmethod
    def load(path: str, *, map_location: str | torch.device = "cpu") -> tuple["TransformerPricePredictor", dict]:
        payload = torch.load(path, map_location=map_location)
        cfg = TransformerConfig(**payload["config"])
        model = TransformerPricePredictor(cfg)
        model.load_state_dict(payload["model"])
        model.eval()
        return model, payload.get("scaler", {}) or {}
