"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

export function TopNav() {
  const router = useRouter();
  const [value, setValue] = useState("AAPL");
  const trimmed = useMemo(() => value.trim().toUpperCase(), [value]);

  function go() {
    if (!trimmed) return;
    router.push(`/stocks/${encodeURIComponent(trimmed)}`);
  }

  return (
    <header className="sticky top-0 z-10 border-b border-white/10 bg-base-900/70 backdrop-blur">
      <div className="flex items-center gap-3 px-4 py-3 md:px-6">
        <div className="flex items-baseline gap-2">
          <div className="text-sm font-semibold text-white">Dashboard</div>
          <div className="hidden text-xs text-white/50 sm:block">Signals, score, and explanation</div>
        </div>

        <div className="ml-auto flex items-center gap-2">
          <div className="hidden text-xs text-white/60 md:block">Jump to symbol</div>
          <input
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder="AAPL"
            className="h-9 w-32 rounded-xl border border-white/10 bg-white/5 px-3 text-sm text-white placeholder:text-white/40 outline-none focus:ring-2 focus:ring-indigo-400/50"
          />
          <button
            onClick={go}
            className="h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 px-4 text-sm font-medium text-white shadow-sm hover:brightness-110"
          >
            Go
          </button>
        </div>
      </div>
    </header>
  );
}

