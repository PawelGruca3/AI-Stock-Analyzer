import type { StockSentimentResponse } from "@/lib/market";
import { formatScore } from "@/lib/format";

const labelStyles = {
  bullish: "bg-emerald-500/15 text-emerald-300 ring-emerald-500/30",
  bearish: "bg-rose-500/15 text-rose-300 ring-rose-500/30",
  neutral: "bg-slate-500/15 text-slate-300 ring-slate-500/30"
};

type Props = {
  sentiment: StockSentimentResponse | null;
};

export function SentimentPanel({ sentiment }: Props) {
  if (!sentiment) {
    return (
      <div className="card p-6">
        <h2 className="text-sm font-semibold text-white">News sentiment</h2>
        <p className="mt-3 text-sm text-white/50">Sentiment data unavailable.</p>
      </div>
    );
  }

  return (
    <div className="card flex h-full flex-col p-6">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-white">News sentiment</h2>
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ${labelStyles[sentiment.label]}`}
        >
          {sentiment.label}
        </span>
      </div>
      <p className="mt-1 text-xs text-white/50">
        {sentiment.model} · {sentiment.article_count} articles
      </p>

      <div className="mt-4 grid grid-cols-2 gap-3">
        <div className="rounded-xl bg-black/20 px-3 py-2">
          <div className="text-xs text-white/50">Score</div>
          <div className="text-lg font-semibold tabular-nums">{formatScore(sentiment.score, 3)}</div>
        </div>
        <div className="rounded-xl bg-black/20 px-3 py-2">
          <div className="text-xs text-white/50">Strength</div>
          <div className="text-lg font-semibold tabular-nums">
            {(sentiment.magnitude * 100).toFixed(0)}%
          </div>
        </div>
      </div>

      <ul className="mt-4 flex-1 space-y-2 overflow-y-auto">
        {sentiment.articles.slice(0, 5).map((a, i) => (
          <li key={i} className="rounded-lg border border-white/5 bg-white/[0.03] px-3 py-2">
            <div className="line-clamp-2 text-xs text-white/80">{a.headline}</div>
            <div className="mt-1 flex items-center gap-2 text-[10px] text-white/40">
              <span className={`rounded px-1 ring-1 ${labelStyles[a.label]}`}>{a.label}</span>
              <span>score {formatScore(a.score, 2)}</span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
