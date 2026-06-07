"use client";

import type { Interval } from "@stockai/shared";
import type { Candle, StockPredictResponse } from "@/lib/market";
import { StockChart } from "@/components/charts/StockChart";

type Props = {
  symbol: string;
  interval: Interval;
  candles: Candle[];
  prediction: StockPredictResponse | null;
  loading?: boolean;
  error?: string | null;
  onRetry?: () => void;
};

export function StockChartPanel({
  symbol,
  interval,
  candles,
  prediction,
  loading,
  error,
  onRetry
}: Props) {
  if (loading) {
    return (
      <div className="card flex h-[440px] items-center justify-center">
        <div className="text-sm text-white/50">Loading chart…</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card border border-rose-500/20 bg-rose-500/5 p-6">
        <p className="text-sm text-rose-200">{error}</p>
        {onRetry ? (
          <button
            onClick={onRetry}
            className="mt-3 rounded-lg bg-white/10 px-3 py-1.5 text-sm hover:bg-white/15"
          >
            Retry
          </button>
        ) : null}
      </div>
    );
  }

  return (
    <div className="card p-4 md:p-5">
      <div className="mb-3 flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wider text-white/45">Price action</span>
        <span className="text-xs text-white/40">Zoom · pan · forecast overlay</span>
      </div>
      <StockChart candles={candles} interval={interval} prediction={prediction} height={400} />
    </div>
  );
}
