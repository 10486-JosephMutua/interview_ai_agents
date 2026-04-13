import { useState, useEffect } from "react";
import { ArrowLeft, RefreshCw, Users, Activity } from "lucide-react";
import axios from "axios";
import KnowledgeRadar from "./KnowledgeRadar";

const API = import.meta.env.VITE_BACKEND_URL || "http://localhost:5000";
const SC = { active: "#00d4ff", completed: "#00ff9d", waiting: "#fbbf24" };
const HR = { strong_hire: "#00ff9d", hire: "#22c55e", consider: "#fbbf24", no_hire: "#ef4444" };

export default function RecruiterDashboard({ onBack }) {
  const [sessions, setSessions] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [scorecard, setScorecard] = useState(null);

  const fetchSessions = async () => { try { const r = await axios.get(`${API}/api/sessions`); setSessions(r.data); } catch {} };
  const fetchDetail = async (sid) => {
    try {
      const r = await axios.get(`${API}/api/sessions/${sid}`);
      setDetail(r.data);
      if (r.data.status === "completed") {
        const sc = await axios.get(`${API}/api/interview/${sid}/scorecard`);
        setScorecard(sc.data);
      } else setScorecard(null);
    } catch {}
  };

  useEffect(() => { fetchSessions(); const t = setInterval(fetchSessions, 5000); return () => clearInterval(t); }, []);
  useEffect(() => {
    if (!selected) return;
    fetchDetail(selected);
    const t = setInterval(() => fetchDetail(selected), 5000);
    return () => clearInterval(t);
  }, [selected]);

  const meta = sessions.find(([id]) => id === selected)?.[1];

  return (
    <div className="min-h-screen bg-nexus-bg flex flex-col">
      <header className="border-b border-nexus-border px-6 py-3 flex items-center gap-4 glass">
        <button onClick={onBack} className="flex items-center gap-1.5 text-slate-400 hover:text-white transition-colors text-sm"><ArrowLeft size={13} /> Back</button>
        <span className="text-white font-semibold text-sm">Recruiter Dashboard</span>
        <div className="ml-auto flex items-center gap-3">
          <span className="text-xs text-slate-500">{sessions.length} session(s)</span>
          <button onClick={fetchSessions} className="text-slate-500 hover:text-nexus-accent"><RefreshCw size={12} /></button>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Session list */}
        <div className="w-72 border-r border-nexus-border p-4 overflow-y-auto">
          <div className="flex items-center gap-2 mb-4"><Users size={11} className="text-slate-400" /><span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Sessions</span></div>
          {sessions.length === 0
            ? <div className="text-center py-12 text-slate-600 text-xs"><Users size={20} className="mx-auto mb-2 opacity-20" />No sessions yet</div>
            : <div className="space-y-2">
                {sessions.map(([sid, m]) => (
                  <button key={sid} onClick={() => setSelected(sid)}
                    className={`w-full text-left glass rounded-xl p-3 transition-all hover:border-nexus-accent/30 ${selected === sid ? "border-nexus-accent/40 bg-nexus-accent/5" : ""}`}>
                    <div className="flex items-center justify-between mb-0.5">
                      <span className="text-sm font-medium text-white truncate">{m.candidateName}</span>
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded-full border" style={{ color: SC[m.status] || "#94a3b8", borderColor: `${SC[m.status] || "#94a3b8"}40` }}>{m.status?.toUpperCase()}</span>
                    </div>
                    <div className="text-xs text-slate-500">{m.jobTitle} @ {m.company}</div>
                    <div className="flex gap-3 mt-1 text-[10px] text-slate-600 font-mono">
                      <span>Q:{m.questionsAnswered || 0}/12</span>
                      <span>Elo:{m.currentElo || 1200}</span>
                      {m.deal_breakers?.length > 0 && <span className="text-red-400">⚠ Flags:{m.deal_breakers.length}</span>}
                    </div>
                  </button>
                ))}
              </div>
          }
        </div>

        {/* Detail */}
        <div className="flex-1 p-6 overflow-y-auto">
          {!selected
            ? <div className="flex items-center justify-center h-full text-slate-600 text-sm"><div className="text-center"><Activity size={28} className="mx-auto mb-2 opacity-20" />Select a session</div></div>
            : detail && (
                <div className="max-w-3xl space-y-5">
                  {/* Header */}
                  <div className="glass rounded-2xl p-5">
                    <div className="flex items-start justify-between">
                      <div>
                        <h2 className="text-lg font-bold text-white">{detail.candidateName}</h2>
                        <p className="text-slate-400 text-sm">{detail.jobTitle} @ {detail.company}</p>
                      </div>
                      <div className="text-right">
                        <div className="font-bold font-mono text-base" style={{ color: SC[detail.status] }}>{detail.status?.toUpperCase()}</div>
                        <div className="text-xs text-slate-500 font-mono mt-0.5">Elo {detail.currentElo || 1200}</div>
                      </div>
                    </div>
                    <div className="mt-4">
                      <div className="flex justify-between text-xs text-slate-500 mb-1"><span>Progress</span><span>{detail.questionsAnswered || 0}/12</span></div>
                      <div className="w-full h-1.5 bg-nexus-bg rounded-full overflow-hidden">
                        <div className="h-full bg-nexus-accent rounded-full transition-all" style={{ width: `${((detail.questionsAnswered || 0) / 12) * 100}%` }} />
                      </div>
                    </div>
                    {detail.deal_breakers?.length > 0 && (
                      <div className="mt-3 bg-red-500/10 border border-red-500/20 rounded-lg p-2.5">
                        <div className="text-xs text-red-400 font-medium mb-1">⚠ Deal-Breakers Triggered</div>
                        {detail.deal_breakers.map((b, i) => <div key={i} className="text-xs text-red-400/70">• {b}</div>)}
                      </div>
                    )}
                  </div>

                  {/* Live knowledge map */}
                  {detail.knowledgeMap?.radar?.length > 0 && (
                    <div className="glass rounded-2xl p-5">
                      <div className="text-sm font-semibold text-white mb-3">Live Knowledge Map</div>
                      <KnowledgeRadar knowledgeMap={detail.knowledgeMap} />
                    </div>
                  )}

                  {/* Scorecard */}
                  {scorecard && (
                    <div className="glass rounded-2xl p-5 space-y-4">
                      <div className="flex items-center justify-between">
                        <div className="text-sm font-semibold text-white">Final Scorecard</div>
                        <div className="text-sm font-bold px-3 py-1 rounded-full" style={{ color: HR[scorecard.hire_recommendation], background: `${HR[scorecard.hire_recommendation]}15` }}>
                          {scorecard.hire_recommendation?.replace("_", " ").toUpperCase()}
                        </div>
                      </div>

                      {/* JD alignment */}
                      <div className="bg-nexus-bg rounded-xl p-3">
                        <div className="text-xs text-nexus-accent/70 font-medium mb-1">JD Alignment Score</div>
                        <div className="flex items-end gap-2">
                          <span className="text-2xl font-bold text-white">{scorecard.jd_alignment_score}</span>
                          <span className="text-slate-500 text-sm mb-0.5">/100</span>
                        </div>
                        <div className="text-xs text-slate-400 mt-1">{scorecard.jd_requirements_met_summary || scorecard.role_fit_summary}</div>
                      </div>

                      <div className="grid grid-cols-2 gap-3">
                        {[["Overall", scorecard.overall_score], ["Technical", scorecard.technical_score], ["Communication", scorecard.communication_score], ["Problem Solving", scorecard.problem_solving_score]].map(([l, v]) => (
                          <div key={l} className="bg-nexus-bg rounded-xl p-3">
                            <div className="text-xs text-slate-500 mb-1">{l}</div>
                            <div className="text-xl font-bold text-white">{v}<span className="text-slate-500 text-sm">/100</span></div>
                            <div className="w-full h-1 bg-nexus-border rounded-full mt-1.5 overflow-hidden">
                              <div className="h-full rounded-full" style={{ width: `${v}%`, background: v >= 70 ? "#00ff9d" : v >= 50 ? "#fbbf24" : "#ef4444" }} />
                            </div>
                          </div>
                        ))}
                      </div>

                      <div>
                        <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1.5">Narrative</div>
                        <p className="text-xs text-slate-300 leading-relaxed">{scorecard.interview_narrative}</p>
                      </div>

                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <div className="text-xs font-medium text-nexus-green mb-1.5">✅ Strengths</div>
                          {(scorecard.top_strengths || []).map((s, i) => <div key={i} className="text-xs text-slate-400">• {s}</div>)}
                        </div>
                        <div>
                          <div className="text-xs font-medium text-nexus-amber mb-1.5">⚠ Gaps</div>
                          {(scorecard.critical_gaps || []).map((g, i) => <div key={i} className="text-xs text-slate-400">• {g}</div>)}
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )
          }
        </div>
      </div>
    </div>
  );
}
