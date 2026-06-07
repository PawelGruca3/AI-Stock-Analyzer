#!/usr/bin/env python
"""
CLI for offline model comparison (LSTM vs Transformer).

Usage:
  python scripts/run_experiment.py --symbol AAPL --epochs 10
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Allow running from repo root
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ml.data_sources.placeholder import PlaceholderPriceSeriesSource
from app.ml.experiments.runner import comparison_to_dict, run_model_comparison
from app.ml.training import TrainConfig


async def main() -> None:
    parser = argparse.ArgumentParser(description="Compare LSTM vs Transformer on placeholder data")
    parser.add_argument("--symbol", default="AAPL")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--lookback", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--length", type=int, default=1500)
    parser.add_argument("--save-dir", default="models/experiments")
    args = parser.parse_args()

    source = PlaceholderPriceSeriesSource()
    close = await source.get_close_series(args.symbol, length=args.length)
    result = run_model_comparison(
        close,
        symbol=args.symbol,
        lookback=args.lookback,
        train_cfg=TrainConfig(epochs=args.epochs, seed=args.seed),
        save_dir=args.save_dir,
    )
    print(json.dumps(comparison_to_dict(result), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
