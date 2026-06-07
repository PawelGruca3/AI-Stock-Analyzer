"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { useParams } from "next/navigation";
import type { Interval } from "@stockai/shared";
import { StockChartPanel } from "@/components/charts/StockChartPanel";
import { ExplanationPanel } from "@/components/dashboard/ExplanationPanel";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { SentimentPanel } from "@/components/dashboard/SentimentPanel";
import { useStockDashboard } from "@/hooks/useStockDashboard";
import { formatPct, formatUsd } from "@/lib/format";

const intervals: Interval[] = ["1d", "1wk", "1mo"];

export default function StockDetailPage() {
  const params = useParams<{ symbol: string }>();
  const symbol = useMemo(() => (params?.symbol ? String(params.symbol).toUpperCase() : ""), [params?.symbol]);
  const [interval, setInterval] = useState<Interval>("1d");

  const { data, loading, loadingExplain, error, explainError, predictedDeltaPct, refresh } =
    useStockDashboard(symbol, interval);

  const sentimentAccent =
    data?.sentiment?.label === "bullish"
      ? "positive"
      : data?.sentiment?.label === "bearish"
        ? "negative"
        : "neutral";

  return (
    <div className="mx-auto w-full max-w-7xl space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <Link href="/" className="text-xs text-white/45 hover:text-white/70">
            ← Markets
          </Link>
          <div className="mt-2 flex items-baseline gap-3">
            <h1 className="text-3xl font-bold tracking-tight">{symbol || "—"}</h1>
            {data ? (
              <>
                <span className="text-2xl font-semibold tabular-nums text-white">
                  {formatUsd(data.currentPrice)}
                </span>
                {data.priceChangePct != null ? (
                  <span
                    className={
                      data.priceChangePct >= 0 ? "text-sm text-emerald-400" : "text-sm text-rose-400"
                    }
                  >
                    {formatPct(data.priceChangePct)}
                  </span>
                ) : null}
              </>
            ) : null}
          </div>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={interval}
            onChange={(e) => setInterval(e.target.value as Interval)}
            className="h-9 rounded-lg border border-white/10 bg-white/5 px-3 text-sm text-white outline-none focus:ring-2 focus:ring-indigo-500/40"
          >
            {intervals.map((i) => (
              <option key={i} value={i}>
                {i}
              </option>
            ))}
          </select>
          <button
            onClick={refresh}
            disabled={loading}
            className="h-9 rounded-lg border border-white/10 bg-white/5 px-4 text-sm text-white/80 hover:bg-white/10 disabled:opacity-50"
          >
            Refresh
          </button>
        </div>
      </div>

      {error ? (
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
          {error}
          <button onClick={refresh} className="ml-3 underline hover:no-underline">
            Retry
          </button>
        </div>
      ) : null}

      {/* KPI row */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Current price"
          value={loading ? "—" : formatUsd(data?.currentPrice ?? 0)}
          sub={data?.priceChangePct != null ? `1d ${formatPct(data.priceChangePct)}` : undefined}
        />
        <MetricCard
          label="Predicted price"
          accent="violet"
          value={
            loading
              ? "—"
              : data?.prediction
                ? formatUsd(data.prediction.predicted_price)
                : "N/A"
          }
          sub={
            predictedDeltaPct != null
              ? `vs current ${formatPct(predictedDeltaPct)}`
              : data?.prediction?.model_used
          }
        />
        <MetricCard
          label="Prediction confidence"
          accent="violet"
          value={
            loading
              ? "—"
              : data?.prediction
                ? `${(data.prediction.confidence * 100).toFixed(0)}%`
                : "N/A"
          }
          sub={
            data?.prediction?.components?.length
              ? `LSTM ${Math.round((data.prediction.components[0]?.confidence ?? 0) * 100)}% · TF ${Math.round((data.prediction.components[1]?.confidence ?? 0) * 100)}%`
              : data?.prediction?.model_used
          }
        />
        <MetricCard
          label="Sentiment score"
          accent={sentimentAccent}
          value={
            loading
              ? "—"
              : data?.sentiment
                ? data.sentiment.score.toFixed(3)
                : "N/A"
          }
          sub={
            data?.sentiment
              ? `${data.sentiment.label} · ${(data.sentiment.magnitude * 100).toFixed(0)}% strength`
              : undefined
          }
        />
      </div>

      {/* Chart */}
      <StockChartPanel
        symbol={symbol}
        interval={interval}
        candles={data?.candles ?? []}
        prediction={data?.prediction ?? null}
        loading={loading}
        error={error ?? undefined}
        onRetry={refresh}
      />

      {/* Insights row */}
      <div className="grid gap-4 lg:grid-cols-2">
        <ExplanationPanel
          explain={data?.explain ?? null}
          loading={loadingExplain}
          error={explainError}
        />
        <SentimentPanel sentiment={data?.sentiment ?? null} />
      </div>
    </div>
  );
}
