export type Interval = "1d" | "1wk" | "1mo";
export interface HealthResponse {
    status: "ok";
    service: string;
}
export interface StockAnalysisRequest {
    symbol: string;
    interval: Interval;
    horizonDays: number;
}
export interface StockAnalysisResponse {
    symbol: string;
    interval: Interval;
    horizonDays: number;
    generatedAt: string;
    signals: {
        score: number;
        label: "bearish" | "neutral" | "bullish";
        confidence: number;
    };
    explanation: string;
}
//# sourceMappingURL=index.d.ts.map