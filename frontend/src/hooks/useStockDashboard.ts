"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import type { Interval } from "@stockai/shared";
import {
  fetchStockExplain,
  fetchStockHistory,
  fetchStockPredict,
  fetchStockSentiment
} from "@/lib/api";
import type {
  Candle,
  StockExplainResponse,
  StockPredictResponse,
  StockSentimentResponse
} from "@/lib/market";

export type StockDashboardData = {
  candles: Candle[];
  currentPrice: number;
  priceChangePct: number | null;
  prediction: StockPredictResponse | null;
  sentiment: StockSentimentResponse | null;
  explain: StockExplainResponse | null;
};

export function useStockDashboard(symbol: string, interval: Interval, lookback = 30) {
  const [data, setData] = useState<StockDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadingExplain, setLoadingExplain] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [explainError, setExplainError] = useState<string | null>(null);

  const load = useCallback(
    async (signal: AbortSignal) => {
      if (!symbol) return;
      setLoading(true);
      setError(null);
      setExplainError(null);
      setData(null);

      try {
        const [history, prediction, sentiment] = await Promise.all([
          fetchStockHistory(symbol, { interval, limit: 180, signal }),
          fetchStockPredict(symbol, { lookback, signal }).catch(() => null),
          fetchStockSentiment(symbol, { limit: 8, signal }).catch(() => null)
        ]);

        const candles = history.candles;
        const last = candles[candles.length - 1];
        const prev = candles[candles.length - 2];
        const currentPrice = prediction?.current_price ?? last?.c ?? 0;
        const priceChangePct =
          last && prev && prev.c > 0 ? ((last.c - prev.c) / prev.c) * 100 : null;

        setData({
          candles,
          currentPrice,
          priceChangePct,
          prediction,
          sentiment,
          explain: null
        });
      } catch (e) {
        if (signal.aborted) return;
        setError(e instanceof Error ? e.message : String(e));
      } finally {
        if (!signal.aborted) setLoading(false);
      }

      // SHAP explain can be slow — fetch without blocking initial paint
      if (!signal.aborted) {
        setLoadingExplain(true);
        try {
          const explain = await fetchStockExplain(symbol, { lookback, signal });
          if (!signal.aborted) {
            setData((d) => (d ? { ...d, explain } : d));
          }
        } catch (e) {
          if (!signal.aborted) {
            setExplainError(e instanceof Error ? e.message : String(e));
          }
        } finally {
          if (!signal.aborted) setLoadingExplain(false);
        }
      }
    },
    [symbol, interval, lookback]
  );

  useEffect(() => {
    const ac = new AbortController();
    load(ac.signal);
    return () => ac.abort();
  }, [load]);

  const predictedDeltaPct = useMemo(() => {
    if (!data?.prediction || !data.currentPrice) return null;
    return ((data.prediction.predicted_price - data.currentPrice) / data.currentPrice) * 100;
  }, [data]);

  return {
    data,
    loading,
    loadingExplain,
    error,
    explainError,
    predictedDeltaPct,
    refresh: () => load(new AbortController().signal)
  };
}
