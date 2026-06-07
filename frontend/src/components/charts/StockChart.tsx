"use client";

import { useEffect, useRef } from "react";
import {
  ColorType,
  LineStyle,
  createChart,
  type CandlestickData,
  type IChartApi,
  type ISeriesApi,
  type LineData
} from "lightweight-charts";
import type { Interval } from "@stockai/shared";
import type { Candle, StockPredictResponse } from "@/lib/market";
import { buildPredictionOverlay, candlesToSeries } from "@/lib/chart-utils";

type Props = {
  candles: Candle[];
  interval: Interval;
  prediction?: StockPredictResponse | null;
  height?: number;
};

export function StockChart({ candles, interval, prediction, height = 420 }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const candleSeriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const forecastSeriesRef = useRef<ISeriesApi<"Line"> | null>(null);
  const priceLineRefs = useRef<ReturnType<ISeriesApi<"Candlestick">["createPriceLine"]>[]>([]);

  useEffect(() => {
    if (!containerRef.current) return;

    const chart = createChart(containerRef.current, {
      height,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#94a3b8"
      },
      grid: {
        vertLines: { color: "rgba(255,255,255,0.06)" },
        horzLines: { color: "rgba(255,255,255,0.06)" }
      },
      crosshair: { mode: 1 },
      rightPriceScale: { borderColor: "rgba(255,255,255,0.12)" },
      timeScale: {
        borderColor: "rgba(255,255,255,0.12)",
        timeVisible: true,
        secondsVisible: false
      },
      handleScroll: { vertTouchDrag: false },
      handleScale: {
        axisPressedMouseMove: { time: true, price: true },
        mouseWheel: true,
        pinch: true
      }
    });

    const candleSeries = chart.addCandlestickSeries({
      upColor: "#34d399",
      downColor: "#f87171",
      borderUpColor: "#34d399",
      borderDownColor: "#f87171",
      wickUpColor: "#34d399",
      wickDownColor: "#f87171"
    });

    const forecastSeries = chart.addLineSeries({
      color: "#a78bfa",
      lineWidth: 2,
      lineStyle: LineStyle.Dashed,
      crosshairMarkerVisible: true,
      priceLineVisible: false,
      lastValueVisible: true,
      title: "Forecast"
    });

    chartRef.current = chart;
    candleSeriesRef.current = candleSeries;
    forecastSeriesRef.current = forecastSeries;

    const resize = () => {
      if (containerRef.current) {
        chart.applyOptions({ width: containerRef.current.clientWidth });
      }
    };
    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(containerRef.current);

    return () => {
      observer.disconnect();
      chart.remove();
      chartRef.current = null;
      candleSeriesRef.current = null;
      forecastSeriesRef.current = null;
      priceLineRefs.current = [];
    };
  }, [height]);

  useEffect(() => {
    const candleSeries = candleSeriesRef.current;
    const forecastSeries = forecastSeriesRef.current;
    const chart = chartRef.current;
    if (!candleSeries || !forecastSeries || !chart) return;

    const series = candlesToSeries(candles);
    candleSeries.setData(series as CandlestickData[]);

    for (const line of priceLineRefs.current) {
      candleSeries.removePriceLine(line);
    }
    priceLineRefs.current = [];

    if (prediction && series.length > 0) {
      const { forecastLine, priceLines } = buildPredictionOverlay(series, prediction, interval);
      forecastSeries.setData(forecastLine as LineData[]);
      for (const pl of priceLines) {
        const ref = candleSeries.createPriceLine({
          price: pl.price,
          color: pl.color,
          lineWidth: 1,
          lineStyle: LineStyle.Dashed,
          axisLabelVisible: true,
          title: pl.title
        });
        priceLineRefs.current.push(ref);
      }
    } else {
      forecastSeries.setData([]);
    }

    chart.timeScale().fitContent();
  }, [candles, interval, prediction]);

  return (
    <div className="w-full">
      <div ref={containerRef} className="w-full rounded-xl" />
      <div className="mt-3 flex flex-wrap gap-4 text-xs text-white/60">
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-2 w-2 rounded-full bg-emerald-400" />
          Bullish candle
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-2 w-2 rounded-full bg-rose-400" />
          Bearish candle
        </span>
        {prediction ? (
          <>
            <span className="flex items-center gap-1.5">
              <span className="inline-block h-0.5 w-4 border-t-2 border-dashed border-violet-400" />
              Ensemble forecast
            </span>
            <span>Scroll to zoom · drag to pan</span>
          </>
        ) : (
          <span>Scroll to zoom · drag to pan</span>
        )}
      </div>
    </div>
  );
}
