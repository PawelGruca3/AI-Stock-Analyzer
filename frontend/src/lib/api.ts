import type { Interval, StockAnalysisRequest, StockAnalysisResponse } from "@stockai/shared";
import { getApiBaseUrl } from "@/lib/config";
import type {
  StockExplainResponse,
  StockHistoryResponse,
  StockPredictResponse,
  StockSentimentResponse
} from "@/lib/market";

export async function analyzeStock(
  req: StockAnalysisRequest,
  opts?: { signal?: AbortSignal }
): Promise<StockAnalysisResponse> {
  const res = await fetch(`${getApiBaseUrl()}/api/analyze`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(req),
    signal: opts?.signal
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Backend error (${res.status}): ${text || res.statusText}`);
  }
  return (await res.json()) as StockAnalysisResponse;
}

export async function fetchStockHistory(
  symbol: string,
  opts?: { interval?: Interval; limit?: number; signal?: AbortSignal }
): Promise<StockHistoryResponse> {
  const params = new URLSearchParams();
  if (opts?.interval) params.set("interval", opts.interval);
  if (opts?.limit) params.set("limit", String(opts.limit));
  const qs = params.toString();
  const res = await fetch(
    `${getApiBaseUrl()}/stocks/${encodeURIComponent(symbol)}/history${qs ? `?${qs}` : ""}`,
    { signal: opts?.signal }
  );
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`History error (${res.status}): ${text || res.statusText}`);
  }
  return (await res.json()) as StockHistoryResponse;
}

export async function fetchStockPredict(
  symbol: string,
  opts?: { lookback?: number; signal?: AbortSignal }
): Promise<StockPredictResponse> {
  const params = new URLSearchParams();
  if (opts?.lookback) params.set("lookback", String(opts.lookback));
  const qs = params.toString();
  const res = await fetch(
    `${getApiBaseUrl()}/stocks/${encodeURIComponent(symbol)}/predict${qs ? `?${qs}` : ""}`,
    { signal: opts?.signal }
  );
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Predict error (${res.status}): ${text || res.statusText}`);
  }
  return (await res.json()) as StockPredictResponse;
}

export async function fetchStockSentiment(
  symbol: string,
  opts?: { limit?: number; signal?: AbortSignal }
): Promise<StockSentimentResponse> {
  const params = new URLSearchParams();
  if (opts?.limit) params.set("limit", String(opts.limit));
  const qs = params.toString();
  const res = await fetch(
    `${getApiBaseUrl()}/stocks/${encodeURIComponent(symbol)}/sentiment${qs ? `?${qs}` : ""}`,
    { signal: opts?.signal }
  );
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Sentiment error (${res.status}): ${text || res.statusText}`);
  }
  return (await res.json()) as StockSentimentResponse;
}

export async function fetchStockExplain(
  symbol: string,
  opts?: { lookback?: number; signal?: AbortSignal }
): Promise<StockExplainResponse> {
  const params = new URLSearchParams();
  if (opts?.lookback) params.set("lookback", String(opts.lookback));
  const qs = params.toString();
  const res = await fetch(
    `${getApiBaseUrl()}/stocks/${encodeURIComponent(symbol)}/explain${qs ? `?${qs}` : ""}`,
    { signal: opts?.signal }
  );
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Explain error (${res.status}): ${text || res.statusText}`);
  }
  return (await res.json()) as StockExplainResponse;
}

