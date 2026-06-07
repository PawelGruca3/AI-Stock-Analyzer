import type { StockExplainResponse } from "@/lib/market";

type Props = {
  explain: StockExplainResponse | null;
  loading: boolean;
  error: string | null;
};

export function ExplanationPanel({ explain, loading, error }: Props) {
  return (
    <div className="card flex h-full flex-col p-6">
      <h2 className="text-sm font-semibold text-white">Model explanation</h2>
      <p className="mt-1 text-xs text-white/50">SHAP feature importance · LSTM + Transformer</p>

      {loading ? (
        <div className="mt-6 space-y-3">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-8 animate-pulse rounded-lg bg-white/5" />
          ))}
          <p className="text-xs text-white/40">Computing SHAP values…</p>
        </div>
      ) : null}

      {error && !loading ? (
        <p className="mt-4 text-sm text-amber-300/90">{error}</p>
      ) : null}

      {!loading && explain ? (
        <>
          <p className="mt-4 text-sm leading-relaxed text-white/75">
            {explain.explanation.summary ?? "No summary available."}
          </p>
          <p className="mt-2 text-xs text-white/40">{explain.model_used}</p>

          <div className="mt-5 flex-1 space-y-2">
            <div className="text-xs font-medium uppercase tracking-wider text-white/45">
              Top features
            </div>
            {explain.feature_importance.slice(0, 8).map((f) => (
              <div key={f.feature} className="flex items-center gap-3">
                <div className="w-28 shrink-0 truncate text-xs text-white/60" title={f.feature}>
                  {f.feature.replace("log_return_lag_", "t−")}
                </div>
                <div className="h-2 flex-1 overflow-hidden rounded-full bg-white/10">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-violet-500"
                    style={{ width: `${Math.min(100, f.importance * 100 * 3)}%` }}
                  />
                </div>
                <div className="w-10 text-right text-xs tabular-nums text-white/50">
                  {(f.importance * 100).toFixed(0)}%
                </div>
              </div>
            ))}
          </div>
        </>
      ) : null}

      {!loading && !explain && !error ? (
        <p className="mt-4 text-sm text-white/50">Explanation will appear when analysis completes.</p>
      ) : null}
    </div>
  );
}
