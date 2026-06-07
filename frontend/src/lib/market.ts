import type { Interval } from "@stockai/shared";

export interface Candle {
  t: string;
  o: number;
  h: number;
  l: number;
  c: number;
  v: number;
}

export interface StockHistoryResponse {
  symbol: string;
  interval: Interval;
  candles: Candle[];
  source: string;
}

export interface ModelPredictionComponent {
  model: "lstm" | "transformer";
  predicted_price: number;
  log_return: number;
  confidence: number;
}

export interface StockPredictResponse {
  symbol: string;
  current_price: number;
  predicted_price: number;
  confidence: number;
  model_used: string;
  components: ModelPredictionComponent[];
  generated_at: string;
}

export interface ArticleSentiment {
  headline: string;
  score: number;
  label: "bearish" | "neutral" | "bullish";
  positive: number;
  negative: number;
  neutral: number;
  published_at: string | null;
}

export interface StockSentimentResponse {
  symbol: string;
  score: number;
  magnitude: number;
  label: "bearish" | "neutral" | "bullish";
  article_count: number;
  articles: ArticleSentiment[];
  model: string;
  news_source: string;
  generated_at: string;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
  raw_shap: number;
}

export interface StockExplainResponse {
  symbol: string;
  model_used: string;
  lookback: number;
  feature_importance: FeatureImportance[];
  explanation: {
    method?: string;
    summary?: string;
    models?: Record<string, unknown>;
  };
  generated_at: string;
}
