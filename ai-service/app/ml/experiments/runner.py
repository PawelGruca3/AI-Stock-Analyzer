from __future__ import annotations

import os
from dataclasses import asdict

import torch

from app.ml.dataset import WindowConfig
from app.ml.preprocessing import StandardScaler, close_to_log_returns
from app.ml.registry import ModelType, build_model
from app.ml.training import TrainConfig, train_model
from app.ml.types import ComparisonResult, ModelExperimentResult


def _scaler_state(scaler: StandardScaler) -> dict:
    return {
        "mean": scaler.mean.squeeze().tolist() if scaler.mean is not None else [0.0],
        "std": scaler.std.squeeze().tolist() if scaler.std is not None else [1.0],
        "eps": scaler.eps,
    }


def _save_model(model: torch.nn.Module, path: str, scaler: StandardScaler) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    model.save(path, scaler_state=_scaler_state(scaler), model_type=getattr(model, "model_type", "unknown"))


def _run_single(
    model_type: ModelType,
    series: torch.Tensor,
    *,
    window: WindowConfig,
    train_cfg: TrainConfig,
    device: torch.device,
    save_dir: str | None,
    symbol: str,
    scaler: StandardScaler,
) -> ModelExperimentResult:
    model = build_model(model_type)
    trained, metrics, history = train_model(
        model,
        series,
        window=window,
        train_cfg=train_cfg,
        device=device,
    )
    path: str | None = None
    if save_dir:
        path = os.path.join(save_dir, f"{symbol.upper()}_{model_type}.pt")
        _save_model(trained, path, scaler)
    return ModelExperimentResult(
        model_type=model_type,
        metrics=metrics,
        history=history,
        model_path=path,
    )


def run_model_comparison(
    close: torch.Tensor,
    *,
    symbol: str = "AAPL",
    lookback: int = 30,
    train_cfg: TrainConfig | None = None,
    device: torch.device | None = None,
    save_dir: str | None = "models/experiments",
) -> ComparisonResult:
    """
    Train LSTM and Transformer on the same preprocessed series and compare metrics.
    Winner is chosen by lowest validation loss (SmoothL1).
    """
    train_cfg = train_cfg or TrainConfig()
    device = device or torch.device("cpu")

    feats = close_to_log_returns(close)
    scaler = StandardScaler().fit(feats)
    series = scaler.transform(feats)
    window = WindowConfig(lookback=lookback, horizon=1)

    lstm_result = _run_single(
        "lstm",
        series,
        window=window,
        train_cfg=train_cfg,
        device=device,
        save_dir=save_dir,
        symbol=symbol,
        scaler=scaler,
    )
    transformer_result = _run_single(
        "transformer",
        series,
        window=window,
        train_cfg=train_cfg,
        device=device,
        save_dir=save_dir,
        symbol=symbol,
        scaler=scaler,
    )

    if save_dir:
        scaler_path = os.path.join(save_dir, f"{symbol.upper()}_scaler.pt")
        torch.save({"scaler": _scaler_state(scaler), "symbol": symbol.upper()}, scaler_path)

    l_loss = lstm_result.metrics.val_loss
    t_loss = transformer_result.metrics.val_loss
    if abs(l_loss - t_loss) < 1e-9:
        winner = "tie"
    elif l_loss < t_loss:
        winner = "lstm"
    else:
        winner = "transformer"

    return ComparisonResult(
        symbol=symbol.upper(),
        lookback=lookback,
        epochs=train_cfg.epochs,
        seed=train_cfg.seed,
        lstm=lstm_result,
        transformer=transformer_result,
        winner=winner,
    )


def comparison_to_dict(result: ComparisonResult) -> dict:
    """JSON-serializable summary for API responses."""

    def _model_payload(r: ModelExperimentResult) -> dict:
        return {
            "model_type": r.model_type,
            "model_path": r.model_path,
            "metrics": asdict(r.metrics),
            "history": [asdict(h) for h in r.history],
        }

    return {
        "symbol": result.symbol,
        "lookback": result.lookback,
        "epochs": result.epochs,
        "seed": result.seed,
        "winner": result.winner,
        "comparison": {
            "lstm": _model_payload(result.lstm),
            "transformer": _model_payload(result.transformer),
            "summary": {
                "lstm": {
                    "val_loss": result.lstm.metrics.val_loss,
                    "mae": result.lstm.metrics.mae,
                    "rmse": result.lstm.metrics.rmse,
                    "directional_accuracy": result.lstm.metrics.directional_accuracy,
                },
                "transformer": {
                    "val_loss": result.transformer.metrics.val_loss,
                    "mae": result.transformer.metrics.mae,
                    "rmse": result.transformer.metrics.rmse,
                    "directional_accuracy": result.transformer.metrics.directional_accuracy,
                },
            },
        },
    }
