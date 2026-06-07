export type Interval = "1d" | "1wk" | "1mo";

export interface HealthResponse {
  status: "ok";
  service: string;
}

export interface StockAnalysisRequest {
  symbol: string; // e.g. AAPL
  interval: Interval;
  horizonDays: number; // forecast horizon used by AI model
}

export interface StockAnalysisResponse {
  symbol: string;
  interval: Interval;
  horizonDays: number;
  generatedAt: string; // ISO string
  signals: {
    score: number; // -1..+1
    label: "bearish" | "neutral" | "bullish";
    confidence: number; // 0..1
  };
  explanation: string;
}

