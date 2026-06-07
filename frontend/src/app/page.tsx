"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

const watchlist = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"];

export default function Page() {
  const [symbol, setSymbol] = useState("AAPL");
  const trimmed = useMemo(() => symbol.trim().toUpperCase(), [symbol]);
  const canGo = trimmed.length > 0;

  return (
    <div className="mx-auto w-full max-w-7xl space-y-8">
      <section className="card relative overflow-hidden p-8">
        <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-indigo-500/20 blur-3xl" />
        <div className="relative">
          <p className="text-xs font-medium uppercase tracking-widest text-indigo-300/80">StockAI</p>
          <h1 className="mt-2 max-w-xl text-3xl font-bold tracking-tight text-white">
            AI-powered market intelligence
          </h1>
          <p className="mt-3 max-w-lg text-sm leading-relaxed text-white/60">
            Real-time prices, ensemble forecasts, FinBERT sentiment, and SHAP model explanations — in one
            dashboard.
          </p>

          <div className="mt-8 flex max-w-md flex-col gap-3 sm:flex-row">
            <input
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              placeholder="Enter symbol (e.g. AAPL)"
              className="h-11 flex-1 rounded-xl border border-white/10 bg-black/20 px-4 text-sm text-white placeholder:text-white/35 outline-none focus:ring-2 focus:ring-indigo-500/50"
            />
            <Link
              href={canGo ? `/stocks/${encodeURIComponent(trimmed)}` : "#"}
              className={[
                "inline-flex h-11 items-center justify-center rounded-xl px-6 text-sm font-semibold",
                canGo
                  ? "bg-gradient-to-r from-indigo-500 to-violet-600 text-white shadow-lg shadow-indigo-500/25 hover:brightness-110"
                  : "cursor-not-allowed bg-white/10 text-white/40"
              ].join(" ")}
            >
              Open dashboard
            </Link>
          </div>
        </div>
      </section>

      <section>
        <h2 className="mb-3 text-xs font-medium uppercase tracking-wider text-white/45">Watchlist</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {watchlist.map((s) => (
            <Link
              key={s}
              href={`/stocks/${s}`}
              className="card group p-4 transition hover:border-indigo-500/30 hover:bg-white/[0.07]"
            >
              <div className="text-lg font-semibold text-white group-hover:text-indigo-200">{s}</div>
              <div className="mt-1 text-xs text-white/45">View analysis →</div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
