from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch
import torch.nn as nn


@dataclass(frozen=True)
class ShapExplanation:
    model_type: str
    feature_names: list[str]
    shap_values: list[float]
    base_value: float
    predicted_value: float


def _feature_names(lookback: int) -> list[str]:
    return [f"log_return_lag_{lookback - 1 - i}" for i in range(lookback)]


def build_background_windows(series: torch.Tensor, lookback: int, n_samples: int) -> torch.Tensor:
    """Sample random sliding windows from scaled series (T, 1)."""
    max_start = series.shape[0] - lookback
    if max_start <= 0:
        raise ValueError("Series too short for SHAP background windows")
    n_samples = min(n_samples, max_start)
    idx = torch.randint(0, max_start, (n_samples,))
    windows = torch.stack([series[i : i + lookback] for i in idx], dim=0)
    return windows


class _ScalarWrapper(nn.Module):
    """Wrap sequence model to return a single scalar output for SHAP."""

    def __init__(self, model: nn.Module):
        super().__init__()
        self.model = model

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.model(x)
        if y.ndim == 2:
            y = y[:, -1]
        return y.unsqueeze(-1)


def explain_sequence_model(
    model: nn.Module,
    *,
    instance: torch.Tensor,
    background: torch.Tensor,
    model_type: str,
    device: torch.device,
) -> ShapExplanation:
    """
    Compute SHAP values for one instance (1, lookback, 1) using DeepExplainer.
    """
    import shap

    lookback = instance.shape[1]
    feature_names = _feature_names(lookback)

    wrapped = _ScalarWrapper(model).to(device).eval()
    instance = instance.to(device)
    background = background.to(device)

    explainer = shap.DeepExplainer(wrapped, background)
    shap_values = explainer.shap_values(instance)

    if isinstance(shap_values, list):
        shap_arr = shap_values[0]
    else:
        shap_arr = shap_values

    # (1, lookback, 1) -> (lookback,)
    shap_per_lag = np.asarray(shap_arr).reshape(-1, lookback).mean(axis=0)
    shap_list = [float(v) for v in shap_per_lag]

    with torch.inference_mode():
        pred = float(wrapped(instance).squeeze().detach().cpu().item())

    base = explainer.expected_value
    if isinstance(base, (list, np.ndarray)):
        base_value = float(np.asarray(base).reshape(-1)[0])
    else:
        base_value = float(base)

    return ShapExplanation(
        model_type=model_type,
        feature_names=feature_names,
        shap_values=shap_list,
        base_value=base_value,
        predicted_value=pred,
    )


def aggregate_feature_importance(
    explanations: list[ShapExplanation],
) -> list[dict[str, float | str]]:
    """
    Mean absolute SHAP per feature across models, normalized to sum to 1.
    """
    if not explanations:
        return []
    lookback = len(explanations[0].feature_names)
    importance = np.zeros(lookback, dtype=np.float64)
    names = explanations[0].feature_names
    for exp in explanations:
        importance += np.abs(np.asarray(exp.shap_values, dtype=np.float64))
    importance /= len(explanations)
    total = float(importance.sum()) or 1.0
    normalized = importance / total
    ranked = sorted(
        [
            {"feature": names[i], "importance": float(normalized[i]), "raw_shap": float(importance[i])}
            for i in range(lookback)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )
    return ranked
