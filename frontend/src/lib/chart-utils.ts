import type { Interval } from "@stockai/shared";
import type { Candle, StockPredictResponse } from "@/lib/market";

export type ChartCandle = {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
};

export type ChartPoint = {
  time: string;
  value: number;
};

/** lightweight-charts business-day string (UTC date). */
export function toChartTime(iso: string): string {
  return iso.slice(0, 10);
}

export function addChartTime(time: string, interval: Interval): string {
  const d = new Date(`${time}T00:00:00Z`);
  if (interval === "1wk") d.setUTCDate(d.getUTCDate() + 7);
  else if (interval === "1mo") d.setUTCMonth(d.getUTCMonth() + 1);
  else d.setUTCDate(d.getUTCDate() + 1);
  return d.toISOString().slice(0, 10);
}

export function candlesToSeries(candles: Candle[]): ChartCandle[] {
  return candles
    .map((c) => ({
      time: toChartTime(c.t),
      open: c.o,
      high: c.h,
      low: c.l,
      close: c.c
    }))
    .sort((a, b) => a.time.localeCompare(b.time));
}

export function buildPredictionOverlay(
  candles: ChartCandle[],
  prediction: StockPredictResponse,
  interval: Interval
): { forecastLine: ChartPoint[]; priceLines: { price: number; title: string; color: string }[] } {
  if (candles.length === 0) {
    return { forecastLine: [], priceLines: [] };
  }
  const last = candles[candles.length - 1];
  const forecastTime = addChartTime(last.time, interval);
  const forecastLine: ChartPoint[] = [
    { time: last.time, value: last.close },
    { time: forecastTime, value: prediction.predicted_price }
  ];
  const priceLines = [
    {
      price: prediction.predicted_price,
      title: `Ensemble (${(prediction.confidence * 100).toFixed(0)}%)`,
      color: "#a78bfa"
    },
    ...prediction.components.map((c) => ({
      price: c.predicted_price,
      title: `${c.model.toUpperCase()} (${(c.confidence * 100).toFixed(0)}%)`,
      color: c.model === "lstm" ? "#60a5fa" : "#34d399"
    }))
  ];
  return { forecastLine, priceLines };
}
