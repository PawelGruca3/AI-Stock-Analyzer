import type { ReactNode } from "react";

type Props = {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  accent?: "default" | "positive" | "negative" | "neutral" | "violet";
};

const accentRing: Record<NonNullable<Props["accent"]>, string> = {
  default: "from-white/10 to-white/5",
  positive: "from-emerald-500/20 to-emerald-500/5",
  negative: "from-rose-500/20 to-rose-500/5",
  neutral: "from-slate-500/20 to-slate-500/5",
  violet: "from-violet-500/20 to-violet-500/5"
};

export function MetricCard({ label, value, sub, accent = "default" }: Props) {
  return (
    <div className={`card relative overflow-hidden bg-gradient-to-br ${accentRing[accent]} p-5`}>
      <div className="text-xs font-medium uppercase tracking-wider text-white/50">{label}</div>
      <div className="mt-2 text-2xl font-semibold tabular-nums tracking-tight text-white">{value}</div>
      {sub ? <div className="mt-2 text-sm text-white/60">{sub}</div> : null}
    </div>
  );
}
