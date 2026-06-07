from __future__ import annotations

from dataclasses import dataclass

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split

from .dataset import WindowConfig, WindowedTimeSeriesDataset
from .models.base import align_predictions
from .types import EpochMetrics, Metrics


@dataclass(frozen=True)
class TrainConfig:
    epochs: int = 10
    batch_size: int = 128
    lr: float = 1e-3
    weight_decay: float = 1e-4
    val_split: float = 0.2
    seed: int = 42


def _directional_accuracy(y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
    """Fraction of samples where predicted sign matches actual sign."""
    if y_true.numel() == 0:
        return 0.0
    true_sign = torch.sign(y_true)
    pred_sign = torch.sign(y_pred)
    # Treat exact zeros as positive for stability
    true_sign = torch.where(true_sign == 0, torch.ones_like(true_sign), true_sign)
    pred_sign = torch.where(pred_sign == 0, torch.ones_like(pred_sign), pred_sign)
    return float((true_sign == pred_sign).float().mean().item())


def compute_metrics(y_true: torch.Tensor, y_pred: torch.Tensor, *, loss_value: float) -> Metrics:
    err = (y_pred - y_true).float()
    mae = err.abs().mean().item()
    rmse = torch.sqrt((err**2).mean()).item()
    return Metrics(
        mae=float(mae),
        rmse=float(rmse),
        val_loss=float(loss_value),
        directional_accuracy=_directional_accuracy(y_true, y_pred),
    )


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    loss_fn: nn.Module,
) -> Metrics:
    model.eval()
    ys: list[torch.Tensor] = []
    yhats: list[torch.Tensor] = []
    losses: list[float] = []
    for x, y in loader:
        x = x.to(device)
        y = y.to(device).float()
        yhat = model(x)
        yhat, y_aligned = align_predictions(yhat, y)
        losses.append(float(loss_fn(yhat, y_aligned).item()))
        ys.append(y_aligned.detach())
        yhats.append(yhat.detach())
    y_all = torch.cat(ys)
    yhat_all = torch.cat(yhats)
    avg_loss = sum(losses) / max(len(losses), 1)
    return compute_metrics(y_all, yhat_all, loss_value=avg_loss)


def train_model(
    model: nn.Module,
    series: torch.Tensor,
    *,
    window: WindowConfig,
    train_cfg: TrainConfig,
    device: torch.device,
) -> tuple[nn.Module, Metrics, list[EpochMetrics]]:
    """
    Generic training loop for any sequence model with forward(x) -> yhat.
    """
    torch.manual_seed(train_cfg.seed)
    ds = WindowedTimeSeriesDataset(series, config=window, target_dim=0)

    val_len = max(1, int(len(ds) * train_cfg.val_split))
    train_len = len(ds) - val_len
    train_ds, val_ds = random_split(
        ds, [train_len, val_len], generator=torch.Generator().manual_seed(train_cfg.seed)
    )

    train_loader = DataLoader(train_ds, batch_size=train_cfg.batch_size, shuffle=True, drop_last=False)
    val_loader = DataLoader(val_ds, batch_size=train_cfg.batch_size, shuffle=False, drop_last=False)

    model = model.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=train_cfg.lr, weight_decay=train_cfg.weight_decay)
    loss_fn = nn.SmoothL1Loss()
    history: list[EpochMetrics] = []

    for epoch in range(1, train_cfg.epochs + 1):
        model.train()
        train_losses: list[float] = []
        for x, y in train_loader:
            x = x.to(device)
            y = y.to(device).float()
            yhat = model(x)
            yhat, y_aligned = align_predictions(yhat, y)
            loss = loss_fn(yhat, y_aligned)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            train_losses.append(float(loss.item()))

        val_metrics = evaluate(model, val_loader, device, loss_fn)
        history.append(
            EpochMetrics(
                epoch=epoch,
                train_loss=sum(train_losses) / max(len(train_losses), 1),
                val_loss=val_metrics.val_loss,
                val_mae=val_metrics.mae,
                val_directional_accuracy=val_metrics.directional_accuracy,
            )
        )

    final_metrics = evaluate(model, val_loader, device, loss_fn)
    return model, final_metrics, history
