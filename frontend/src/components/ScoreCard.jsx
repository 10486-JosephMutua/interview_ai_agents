import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { CheckCircle, AlertTriangle, ChevronRight, RefreshCw } from "lucide-react";
import KnowledgeRadar from "./KnowledgeRadar";

const HR = { strong_hire: { label: "Strong Hire ✦", color: "#00ff9d" }, hire: { label: "Hire ✓", color: "#22c55e" }, consider: { label: "Consider", color: "#fbbf24" }, no_hire: { label: "No Hire", color: "#ef4444" } };

function Ring({ value, label, color }) {
  const r = 26, c = 2 * Math.PI * r, off = c - (value / 100) * c;
  return (
    <div className="flex flex-col items-center gap-1.5">
      <div className="relative w-14 h-14">
        <svg width="56" height="56" className="-rotate-90">
          <circle cx="28" cy="28" r={r} stroke="#1e2d4a" strokeWidth="4" fill="none" />
          <circle cx="28" cy="28" r={r} stroke={color} strokeWidth="4" fill="none" strokeDasharray={c} strokeDashoffset={off} strokeLinecap="round" />
        </svg>
        <span className="absolute inset-0 flex items-center justify-center text-xs font-bold text-white">{value}</span>
      </div>
      <span className="text-[10px] text-slate-400 text-center">{label}</span>
    </div>
  );
}

export default function ScoreCard({ scorecard, onBack }) {
  const [showTopics, setShowTopics] = useState(false);
  if (!scorecard) return null;

  const hire = HR[scorecard.hire_recommendation] || HR.consider;
  const topicData = Object.entries(scorecard.topic_breakdown || {}).map(([topic, score]) => ({ topic, score: Number(score) || 0 }));

  return (
    <div className="min-h-screen bg-nexus-bg py-10 px-4">
      <div className="max-w-2xl mx-auto space-y-5">

        {/* Header */}
        <div className="text-center">
          <div className="text-[10px] font-mono text-nexus-accent/50 uppercase tracking-widest mb-3">NexusInterview Scorecard</div>
          <h1 className="text-2xl font-extrabold text-white">{scorecard.candidate_name}</h1>
          <p className="text-slate-400 text-sm mt-1">{scorecard.job_title} @ {scorecard.company} · {scorecard.questions_asked} questions</p>
        </div>

        {/* Hire banner */}
        <div className="glass rounded-2xl p-5 text-center nexus-glow" style={{ borderColor: `${hire.color}40` }}>
          <div className="text-xs text-slate-500 uppercase tracking-widest mb-1">Recommendation</div>
          <div className="text-3xl font-extrabold" style={{ color: hire.color }}>{hire.label}</div>
          <div className="text-xs text-slate-500 mt-1.5">
            Confidence: <span style={{ color: hire.color }}>{scorecard.hire_confidence?.toUpperCase()}</span>
            {" · "}JD Alignment: <span className="text-white font-bold">{scorecard.jd_alignment_score}/100</span>
            {" · "}Elo: <span className="text-nexus-accent">{scorecard.elo_rating}</span>
          </div>
        </div>

        {/* Deal-breakers */}
        {scorecard.deal_breaker_flags?.length > 0 && (
          <div className="bg-red-500/10 border border-red-500/30 rounded-2xl p-4">
            <div className="text-sm font-semibold text-red-400 mb-2">⚠ Deal-Breakers Triggered</div>
            {scorecard.deal_breaker_flags.map((b, i) => <div key={i} className="text-xs text-red-400/70">• {b}</div>)}
          </div>
        )}

        {/* JD alignment detail */}
        <div className="glass rounded-2xl p-5 space-y-3">
          <div className="text-sm font-semibold text-white">JD Alignment</div>
          <div>
            <div className="text-xs text-nexus-green/70 font-medium mb-1.5">Requirements Demonstrated</div>
            {(scorecard.jd_requirements_met || []).length === 0
              ? <div className="text-xs text-slate-500">None recorded</div>
              : (scorecard.jd_requirements_met || []).slice(0, 5).map((r, i) => <div key={i} className="text-xs text-slate-300">✓ {r}</div>)}
          </div>
          <div>
            <div className="text-xs text-nexus-amber/70 font-medium mb-1.5">Requirements Not Shown</div>
            {(scorecard.jd_requirements_missed || []).length === 0
              ? <div className="text-xs text-slate-500">None</div>
              : (scorecard.jd_requirements_missed || []).slice(0, 4).map((r, i) => <div key={i} className="text-xs text-slate-400">✗ {r}</div>)}
          </div>
        </div>

        {/* Score rings */}
        <div className="glass rounded-2xl p-5">
          <div className="text-sm font-semibold text-white mb-4">Scores</div>
          <div className="flex justify-around flex-wrap gap-3">
            <Ring value={scorecard.overall_score || 0} label="Overall" color="#00d4ff" />
            <Ring value={scorecard.technical_score || 0} label="Technical" color="#7c3aed" />
            <Ring value={scorecard.communication_score || 0} label="Comms" color="#22c55e" />
            <Ring value={scorecard.problem_solving_score || 0} label="Problem Solving" color="#fbbf24" />
            <Ring value={scorecard.jd_alignment_score || 0} label="JD Fit" color="#00d4ff" />
          </div>
        </div>

        {/* Narrative */}
        <div className="glass rounded-2xl p-5 space-y-3">
          <div><div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1">Summary</div><p className="text-sm text-slate-300 leading-relaxed">{scorecard.interview_narrative}</p></div>
          <div><div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1">Role Fit</div><p className="text-sm text-slate-300 leading-relaxed">{scorecard.role_fit_summary}</p></div>
        </div>

        {/* Strengths / Gaps */}
        <div className="grid grid-cols-2 gap-4">
          <div className="glass rounded-2xl p-4">
            <div className="flex items-center gap-1.5 mb-2"><CheckCircle size={11} className="text-nexus-green" /><span className="text-xs font-medium text-nexus-green uppercase tracking-wider">Strengths</span></div>
            {(scorecard.top_strengths || []).map((s, i) => <div key={i} className="flex items-start gap-1.5 text-xs text-slate-300 mb-1"><ChevronRight size={9} className="text-nexus-green mt-0.5 flex-shrink-0" />{s}</div>)}
          </div>
          <div className="glass rounded-2xl p-4">
            <div className="flex items-center gap-1.5 mb-2"><AlertTriangle size={11} className="text-nexus-amber" /><span className="text-xs font-medium text-nexus-amber uppercase tracking-wider">Gaps</span></div>
            {(scorecard.critical_gaps || []).map((g, i) => <div key={i} className="flex items-start gap-1.5 text-xs text-slate-300 mb-1"><ChevronRight size={9} className="text-nexus-amber mt-0.5 flex-shrink-0" />{g}</div>)}
          </div>
        </div>

        {/* Knowledge map */}
        {scorecard.knowledge_map?.radar?.length > 0 && (
          <div className="glass rounded-2xl p-5">
            <div className="text-sm font-semibold text-white mb-3">Knowledge Map</div>
            <KnowledgeRadar knowledgeMap={scorecard.knowledge_map} />
          </div>
        )}

        {/* Topic breakdown */}
        {topicData.length > 0 && (
          <div className="glass rounded-2xl p-5">
            <button onClick={() => setShowTopics(!showTopics)} className="flex items-center justify-between w-full text-sm font-semibold text-white">
              Topic Breakdown <ChevronRight size={13} className={`transition-transform ${showTopics ? "rotate-90" : ""}`} />
            </button>
            {showTopics && topicData.length > 0 && (
              <div className="mt-4">
                <ResponsiveContainer width="100%" height={Math.max(120, topicData.length * 28)}>
                  <BarChart data={topicData} layout="vertical" margin={{ left: 8, right: 16 }}>
                    <XAxis type="number" domain={[0, 100]} tick={{ fill: "#475569", fontSize: 9 }} />
                    <YAxis type="category" dataKey="topic" tick={{ fill: "#64748b", fontSize: 9 }} width={90} />
                    <Tooltip contentStyle={{ background: "#0d1428", border: "1px solid #1e2d4a", borderRadius: "8px", fontSize: "11px" }} />
                    <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                      {topicData.map((e, i) => <Cell key={i} fill={e.score >= 70 ? "#00ff9d" : e.score >= 50 ? "#fbbf24" : "#ef4444"} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        )}

        {/* Follow-up questions */}
        {(scorecard.suggested_follow_up_questions || []).length > 0 && (
          <div className="glass rounded-2xl p-5">
            <div className="text-sm font-semibold text-white mb-3">Suggested Follow-up Questions</div>
            {scorecard.suggested_follow_up_questions.map((q, i) => <div key={i} className="text-xs text-slate-400 mb-1.5">› {q}</div>)}
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3 pb-8">
          <button onClick={onBack} className="flex-1 flex items-center justify-center gap-2 bg-nexus-accent text-nexus-bg font-bold py-3.5 rounded-xl hover:bg-nexus-accent/90 transition-all text-sm">
            <RefreshCw size={13} /> New Interview
          </button>
        </div>
      </div>
    </div>
  );
}
