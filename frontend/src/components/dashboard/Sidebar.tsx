import Link from "next/link";

const nav = [
  { href: "/", label: "Home" },
  { href: "/stocks/AAPL", label: "Stocks" }
];

export function Sidebar() {
  return (
    <aside className="hidden md:flex md:w-64 md:flex-col md:gap-2 md:border-r md:border-white/10 md:bg-base-950/40">
      <div className="px-5 py-5">
        <div className="text-sm font-semibold tracking-wide text-white">StockAI</div>
        <div className="mt-1 text-xs text-white/60">AI stock analysis dashboard</div>
      </div>

      <nav className="px-3 pb-5">
        {nav.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className="flex items-center gap-2 rounded-xl px-3 py-2 text-sm text-white/80 hover:bg-white/5 hover:text-white"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-white/30" />
            {item.label}
          </Link>
        ))}
      </nav>

      <div className="mt-auto px-5 py-5 text-xs text-white/50">
        <div className="card px-3 py-3">
          <div className="font-medium text-white/70">Tip</div>
          <div className="mt-1">Open a stock detail page to see signals and explanation.</div>
        </div>
      </div>
    </aside>
  );
}

