from __future__ import annotations

import asyncio
import math
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal, Union

import torch

from app.ml.data_sources.placeholder import PlaceholderPriceSeriesSource
from app.ml.dataset import WindowConfig
from app.ml.experiments.runner import comparison_to_dict, run_model_comparison
from app.ml.models.lstm import LstmConfig, LstmPricePredictor
from app.ml.preprocessing import StandardScaler, close_to_log_returns
from app.ml.explainability.shap_explainer import (
    ShapExplanation,
    aggregate_feature_importance,
    build_background_windows,
    explain_sequence_model,
)
from app.ml.registry import ModelType, build_model, load_checkpoint
from app.ml.training import TrainConfig, train_model
from app.schemas import FeatureImportance, ModelPredictionComponent, PricePredictResponse, StockExplainResponse
from app.settings import settings


@dataclass
class PredictorBundle:
    model: Union[LstmPricePredictor, torch.nn.Module]
    scaler: StandardScaler
    source_name: str
    model_type: str


class PricePredictorService:
    """
    Modular predictor façade. Swap model or data source behind this service.
    """

    def __init__(self) -> None:
        self._device = torch.device(settings.device)
        self._source = PlaceholderPriceSeriesSource()
        self._bundle: PredictorBundle | None = None

    def load_or_init(self) -> PredictorBundle:
        if self._bundle is not None:
            return self._bundle

        path = settings.model_path
        if os.path.exists(path):
            model, scaler_state = load_checkpoint(path, map_location=self._device)
            scaler = StandardScaler(
                mean=torch.tensor(scaler_state["mean"]) if "mean" in scaler_state else None,
                std=torch.tensor(scaler_state["std"]) if "std" in scaler_state else None,
                eps=float(scaler_state.get("eps", 1e-6)),
            )
            model_type = getattr(model, "model_type", "lstm")
            self._bundle = PredictorBundle(
                model=model.to(self._device),
                scaler=scaler,
                source_name=self._source.name,
                model_type=model_type,
            )
            return self._bundle

        cfg = LstmConfig(input_size=1, horizon=1)
        model = LstmPricePredictor(cfg).to(self._device).eval()
        scaler = StandardScaler(mean=torch.zeros(1, 1), std=torch.ones(1, 1))
        self._bundle = PredictorBundle(
            model=model, scaler=scaler, source_name=self._source.name, model_type="lstm"
        )
        return self._bundle

    def _checkpoint_path(self, symbol: str, model_type: ModelType) -> str:
        return os.path.join(settings.models_dir, f"{symbol.upper()}_{model_type}.pt")

    def _load_bundle_for(self, symbol: str, model_type: ModelType) -> PredictorBundle:
        path = self._checkpoint_path(symbol, model_type)
        if os.path.exists(path):
            model, scaler_state = load_checkpoint(path, map_location=self._device)
            scaler = StandardScaler(
                mean=torch.tensor(scaler_state["mean"]) if "mean" in scaler_state else None,
                std=torch.tensor(scaler_state["std"]) if "std" in scaler_state else None,
                eps=float(scaler_state.get("eps", 1e-6)),
            )
            return PredictorBundle(
                model=model.to(self._device).eval(),
                scaler=scaler,
                source_name=self._source.name,
                model_type=model_type,
            )
        model = build_model(model_type).to(self._device).eval()
        return PredictorBundle(
            model=model,
            scaler=StandardScaler(mean=torch.zeros(1, 1), std=torch.ones(1, 1)),
            source_name=self._source.name,
            model_type=model_type,
        )

    async def _predict_log_return(
        self, symbol: str, model_type: ModelType, *, lookback: int
    ) -> tuple[float, float, bool]:
        """
        Returns (log_return, per_model_confidence, checkpoint_loaded).
        """
        bundle = self._load_bundle_for(symbol, model_type)
        checkpoint_loaded = os.path.exists(self._checkpoint_path(symbol, model_type))
        close = await self._source.get_close_series(symbol, length=lookback + 64)
        feats = close_to_log_returns(close)
        if bundle.scaler.mean is None or not checkpoint_loaded:
            bundle.scaler.fit(feats)
        x = bundle.scaler.transform(feats)[-lookback:].unsqueeze(0).to(self._device)
        with torch.inference_mode():
            yhat = bundle.model(x).squeeze().detach().cpu()
        log_return = float(bundle.scaler.inverse_transform(yhat.reshape(1, 1)).squeeze().item())
        # Higher confidence when a trained checkpoint exists and prediction is moderate.
        magnitude = min(1.0, abs(log_return) * 25.0)
        confidence = 0.85 if checkpoint_loaded else 0.45
        confidence = float(max(0.3, min(0.95, confidence * (0.6 + 0.4 * magnitude))))
        return log_return, confidence, checkpoint_loaded

    async def predict_next_log_return(self, symbol: str, *, lookback: int = 30) -> float:
        bundle = self.load_or_init()
        close = await self._source.get_close_series(symbol, length=lookback + 64)
        feats = close_to_log_returns(close)
        if bundle.scaler.mean is None:
            bundle.scaler.fit(feats)
        x = bundle.scaler.transform(feats)[-lookback:].unsqueeze(0).to(self._device)
        with torch.inference_mode():
            yhat = bundle.model(x).squeeze().detach().cpu()
        yhat = bundle.scaler.inverse_transform(yhat.reshape(1, 1)).squeeze().item()
        return float(yhat)

    @staticmethod
    def _ensemble_confidence(
        r_lstm: float, c_lstm: float, r_tf: float, c_tf: float, *, both_trained: bool
    ) -> float:
        agreement = 1.0 - min(1.0, abs(r_lstm - r_tf) / (abs(r_lstm) + abs(r_tf) + 1e-6))
        base = (c_lstm + c_tf) / 2.0
        score = base * (0.65 + 0.35 * agreement)
        if both_trained:
            score = min(0.95, score + 0.05)
        return float(max(0.25, min(0.95, score)))

    async def predict_price_ensemble(self, symbol: str, *, lookback: int | None = None) -> PricePredictResponse:
        lookback = lookback or settings.default_lookback
        symbol = symbol.upper().strip()
        close = await self._source.get_close_series(symbol, length=lookback + 2)
        current_price = float(close[-1].item())

        r_lstm, c_lstm, lstm_ok = await self._predict_log_return(symbol, "lstm", lookback=lookback)
        r_tf, c_tf, tf_ok = await self._predict_log_return(symbol, "transformer", lookback=lookback)

        r_ensemble = (r_lstm + r_tf) / 2.0
        predicted_price = float(current_price * math.exp(r_ensemble))
        confidence = self._ensemble_confidence(r_lstm, c_lstm, r_tf, c_tf, both_trained=lstm_ok and tf_ok)

        components = [
            ModelPredictionComponent(
                model="lstm",
                predicted_price=float(current_price * math.exp(r_lstm)),
                log_return=r_lstm,
                confidence=c_lstm,
            ),
            ModelPredictionComponent(
                model="transformer",
                predicted_price=float(current_price * math.exp(r_tf)),
                log_return=r_tf,
                confidence=c_tf,
            ),
        ]
        model_used = "ensemble(lstm+transformer)"
        if not lstm_ok and not tf_ok:
            model_used = "ensemble(lstm+transformer, untrained)"
        elif not lstm_ok or not tf_ok:
            model_used = "ensemble(lstm+transformer, partial)"

        return PricePredictResponse(
            symbol=symbol,
            current_price=current_price,
            predicted_price=predicted_price,
            confidence=confidence,
            model_used=model_used,
            components=components,
            generated_at=datetime.now(UTC),
        )

    async def _prepare_model_inputs(
        self, symbol: str, model_type: ModelType, *, lookback: int
    ) -> tuple[PredictorBundle, torch.Tensor, torch.Tensor]:
        bundle = self._load_bundle_for(symbol, model_type)
        checkpoint_loaded = os.path.exists(self._checkpoint_path(symbol, model_type))
        close = await self._source.get_close_series(symbol, length=lookback + 128)
        feats = close_to_log_returns(close)
        if bundle.scaler.mean is None or not checkpoint_loaded:
            bundle.scaler.fit(feats)
        series = bundle.scaler.transform(feats)
        instance = series[-lookback:].unsqueeze(0)
        background = build_background_windows(series, lookback, settings.shap_background_samples)
        return bundle, instance, background

    def _explain_model_sync(
        self,
        bundle: PredictorBundle,
        instance: torch.Tensor,
        background: torch.Tensor,
    ) -> ShapExplanation:
        return explain_sequence_model(
            bundle.model,
            instance=instance,
            background=background,
            model_type=bundle.model_type,
            device=self._device,
        )

    async def explain_price_ensemble(self, symbol: str, *, lookback: int | None = None) -> StockExplainResponse:
        lookback = lookback or settings.default_lookback
        symbol = symbol.upper().strip()

        lstm_bundle, lstm_x, lstm_bg = await self._prepare_model_inputs(symbol, "lstm", lookback=lookback)
        tf_bundle, tf_x, tf_bg = await self._prepare_model_inputs(symbol, "transformer", lookback=lookback)

        lstm_exp, tf_exp = await asyncio.gather(
            asyncio.to_thread(self._explain_model_sync, lstm_bundle, lstm_x, lstm_bg),
            asyncio.to_thread(self._explain_model_sync, tf_bundle, tf_x, tf_bg),
        )

        feature_importance = aggregate_feature_importance([lstm_exp, tf_exp])
        top = feature_importance[:3]
        summary_parts = [
            f"{item['feature']} ({item['importance']:.2f})" for item in top
        ]
        summary = (
            "Top drivers of the ensemble log-return forecast: " + ", ".join(summary_parts)
            if summary_parts
            else "No dominant features identified."
        )

        lstm_ok = os.path.exists(self._checkpoint_path(symbol, "lstm"))
        tf_ok = os.path.exists(self._checkpoint_path(symbol, "transformer"))
        model_used = "ensemble(lstm+transformer)"
        if not lstm_ok and not tf_ok:
            model_used = "ensemble(lstm+transformer, untrained)"
        elif not lstm_ok or not tf_ok:
            model_used = "ensemble(lstm+transformer, partial)"

        explanation = {
            "method": "shap.DeepExplainer",
            "summary": summary,
            "models": {
                "lstm": {
                    "base_value": lstm_exp.base_value,
                    "predicted_value": lstm_exp.predicted_value,
                    "shap_values": lstm_exp.shap_values,
                    "feature_names": lstm_exp.feature_names,
                },
                "transformer": {
                    "base_value": tf_exp.base_value,
                    "predicted_value": tf_exp.predicted_value,
                    "shap_values": tf_exp.shap_values,
                    "feature_names": tf_exp.feature_names,
                },
            },
        }

        return StockExplainResponse(
            symbol=symbol,
            model_used=model_used,
            lookback=lookback,
            feature_importance=[FeatureImportance(**row) for row in feature_importance],
            explanation=explanation,
            generated_at=datetime.now(UTC),
        )

    async def train_and_save(
        self,
        symbol: str,
        *,
        lookback: int = 30,
        series_length: int = 1500,
        epochs: int = 10,
        out_path: str | None = None,
        model_type: str = "lstm",
    ) -> dict:
        close = await self._source.get_close_series(symbol, length=series_length)
        feats = close_to_log_returns(close)
        scaler = StandardScaler().fit(feats)
        series = scaler.transform(feats)

        model = build_model(model_type)  # type: ignore[arg-type]
        model, metrics, history = train_model(
            model,
            series,
            window=WindowConfig(lookback=lookback, horizon=1),
            train_cfg=TrainConfig(epochs=epochs),
            device=self._device,
        )

        path = out_path or settings.model_path
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        model.save(
            path,
            scaler_state={
                "mean": scaler.mean.squeeze().tolist() if scaler.mean is not None else [0.0],
                "std": scaler.std.squeeze().tolist() if scaler.std is not None else [1.0],
                "eps": scaler.eps,
            },
            model_type=model_type,
        )
        self._bundle = PredictorBundle(
            model=model.to(self._device).eval(),
            scaler=scaler,
            source_name=self._source.name,
            model_type=model_type,
        )
        return {
            "symbol": symbol.upper(),
            "model_type": model_type,
            "saved_to": path,
            "mae": metrics.mae,
            "rmse": metrics.rmse,
            "val_loss": metrics.val_loss,
            "directional_accuracy": metrics.directional_accuracy,
            "epochs": len(history),
        }

    async def compare_models(
        self,
        symbol: str,
        *,
        lookback: int = 30,
        series_length: int = 1500,
        epochs: int = 10,
        seed: int = 42,
        save_dir: str | None = "models/experiments",
    ) -> dict:
        close = await self._source.get_close_series(symbol, length=series_length)
        result = run_model_comparison(
            close,
            symbol=symbol,
            lookback=lookback,
            train_cfg=TrainConfig(epochs=epochs, seed=seed),
            device=self._device,
            save_dir=save_dir,
        )
        return comparison_to_dict(result)


predictor_service = PricePredictorService()
