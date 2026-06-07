from __future__ import annotations

from dataclasses import asdict, dataclass

import torch


@dataclass(frozen=True)
class LstmConfig:
    input_size: int = 1
    hidden_size: int = 64
    num_layers: int = 2
    dropout: float = 0.1
    horizon: int = 1


class LstmPricePredictor(torch.nn.Module):
    model_type: str = "lstm"

    def __init__(self, cfg: LstmConfig):
        super().__init__()
        self.cfg = cfg
        self.lstm = torch.nn.LSTM(
            input_size=cfg.input_size,
            hidden_size=cfg.hidden_size,
            num_layers=cfg.num_layers,
            dropout=cfg.dropout if cfg.num_layers > 1 else 0.0,
            batch_first=True,
        )
        self.head = torch.nn.Sequential(
            torch.nn.LayerNorm(cfg.hidden_size),
            torch.nn.Linear(cfg.hidden_size, cfg.horizon),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        last = out[:, -1, :]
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
    def load(path: str, *, map_location: str | torch.device = "cpu") -> tuple["LstmPricePredictor", dict]:
        payload = torch.load(path, map_location=map_location)
        cfg = LstmConfig(**payload["config"])
        model = LstmPricePredictor(cfg)
        model.load_state_dict(payload["model"])
        model.eval()
        return model, payload.get("scaler", {}) or {}
