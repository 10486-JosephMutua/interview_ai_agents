import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip } from "recharts";

export default function KnowledgeRadar({ knowledgeMap }) {
  const data = knowledgeMap?.radar || [];
  if (!data.length) return <div className="flex items-center justify-center h-40 text-slate-600 text-xs">Awaiting answers...</div>;
  return (
    <ResponsiveContainer width="100%" height={200}>
      <RadarChart data={data} margin={{ top: 8, right: 16, bottom: 8, left: 16 }}>
        <PolarGrid stroke="#1e2d4a" />
        <PolarAngleAxis dataKey="topic" tick={{ fill: "#64748b", fontSize: 9, fontFamily: "Inter" }} />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: "#475569", fontSize: 8 }} axisLine={false} tickCount={3} />
        <Radar name="Knowledge" dataKey="score" stroke="#00d4ff" fill="#00d4ff" fillOpacity={0.15} strokeWidth={2} dot={{ fill: "#00d4ff", r: 2 }} />
        <Tooltip contentStyle={{ background: "#0d1428", border: "1px solid #1e2d4a", borderRadius: "8px", fontSize: "11px", color: "#e2e8f0" }} formatter={v => [`${v}/100`, "Score"]} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
