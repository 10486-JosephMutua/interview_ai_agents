import { TrendingUp } from "lucide-react";

const LEVELS = [
  { label: "Entry", max: 1000, color: "#22c55e" },
  { label: "Junior", max: 1200, color: "#84cc16" },
  { label: "Mid", max: 1500, color: "#fbbf24" },
  { label: "Senior", max: 1800, color: "#f97316" },
  { label: "Staff", max: 2400, color: "#ef4444" },
];

export default function DifficultyMeter({ elo = 1200, questionsAsked = 0, maxQ = 12 }) {
  const level = LEVELS.find(l => elo < l.max) || LEVELS[4];
  const pct = Math.max(2, Math.min(98, ((elo - 800) / 1600) * 100));

  return (
    <div className="glass rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-1.5">
          <TrendingUp size={12} className="text-nexus-accent" />
          <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Difficulty</span>
        </div>
        <span className="font-mono text-xs text-slate-500">{questionsAsked}/{maxQ} Q</span>
      </div>
      <div className="flex items-center justify-between mb-2">
        <span className="font-bold text-sm" style={{ color: level.color }}>{level.label}</span>
        <span className="font-mono text-xs text-slate-500">Elo {elo}</span>
      </div>
      <div className="w-full h-1.5 bg-nexus-bg rounded-full overflow-hidden">
        <div className="h-full rounded-full transition-all duration-700" style={{ width: `${pct}%`, background: `linear-gradient(90deg, #22c55e, ${level.color})` }} />
      </div>
      <div className="flex justify-between mt-1.5">
        {LEVELS.map(l => (
          <span key={l.label} className="text-[9px] font-mono" style={{ color: l.label === level.label ? level.color : "#334155" }}>{l.label}</span>
        ))}
      </div>
    </div>
  );
}
