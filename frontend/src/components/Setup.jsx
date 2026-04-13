import { useState, useEffect } from "react";
import { Zap, BarChart2, ChevronRight, Briefcase, MapPin, Star } from "lucide-react";
import axios from "axios";

const API = import.meta.env.VITE_BACKEND_URL || "http://localhost:5000";

const SENIORITY_COLOR = { entry: "#22c55e", junior: "#84cc16", mid: "#fbbf24", senior: "#f97316", "mid-senior": "#f97316", staff: "#ef4444" };

export default function Setup({ onStart, onRecruiter }) {
  const [jobs, setJobs] = useState([]);
  const [selected, setSelected] = useState(null);
  const [jobDetail, setJobDetail] = useState(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    axios.get(`${API}/api/jobs`).then(r => setJobs(r.data)).catch(() => setError("Cannot reach backend"));
  }, []);

  const handleSelectJob = async (job) => {
    setSelected(job.job_id);
    const r = await axios.get(`${API}/api/jobs/${job.job_id}`);
    setJobDetail(r.data);
  };

  const handleStart = async () => {
    if (!name.trim()) { setError("Enter candidate name"); return; }
    if (!selected) { setError("Select a job"); return; }
    setLoading(true); setError("");
    try {
      const r = await axios.post(`${API}/api/interview/start`, { candidateName: name, jobId: selected });
      onStart(r.data.sessionId);
    } catch { setError("Failed to start. Is the backend running?"); }
    finally { setLoading(false); }
  };

  return (
    /* 1. Set the outer container to exactly the screen height and hide overflow */
    <div className="h-screen bg-nexus-bg flex flex-col overflow-hidden">
      
      {/* Header - Fixed height */}
      <header className="h-16 border-b border-nexus-border px-8 py-4 flex items-center justify-between glass shrink-0 z-20">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-nexus-accent/20 flex items-center justify-center nexus-glow">
            <Zap size={15} className="text-nexus-accent" />
          </div>
          <span className="font-bold text-white text-lg">NexusInterview</span>
          <span className="text-[10px] font-mono text-nexus-accent/60 border border-nexus-accent/20 px-2 py-0.5 rounded">AI · ADAPTIVE · ELO-RATED</span>
        </div>
        <button onClick={onRecruiter} className="flex items-center gap-2 text-sm text-slate-400 hover:text-nexus-accent transition-colors">
          <BarChart2 size={13} /> Recruiter Dashboard
        </button>
      </header>

      {/* 2. Main container takes the remaining space and hides overflow */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-6 overflow-hidden">
        
        {/* Hero Section - Optional: If you want this to stay at the top, keep it here. 
            If it's too big, you might want to move it inside the columns. */}
        <div className="text-center mb-6 shrink-0">
          <h1 className="text-3xl font-extrabold text-white mb-2">
            The Interview That <span className="text-transparent bg-clip-text bg-gradient-to-r from-nexus-accent to-nexus-purple">Adapts to You</span>
          </h1>
          <p className="text-slate-400 text-sm max-w-xl mx-auto">
            Candidates are evaluated against a specific job description. Difficulty adjusts live using Elo ratings.
          </p>
        </div>

        {/* 3. The Grid Container - Must be h-full */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 h-[calc(100%-120px)]">
          
          {/* LEFT COLUMN: Job Listings */}
          <div className="flex flex-col h-full overflow-hidden">
            <div className="flex items-center gap-2 mb-4 shrink-0">
              <Briefcase size={13} className="text-nexus-accent" />
              <span className="text-sm font-semibold text-white uppercase tracking-wider">Open Positions</span>
              <span className="text-xs text-slate-500">({jobs.length} roles)</span>
            </div>

            {/* Scrollable Area */}
            <div className="flex-1 overflow-y-auto pr-2 custom-scrollbar space-y-3">
              {jobs.length === 0 && !error && (
                <div className="text-slate-500 text-sm text-center py-8">Loading jobs...</div>
              )}
              {jobs.map(job => (
                <button key={job.job_id} onClick={() => handleSelectJob(job)}
                  className={`w-full text-left glass rounded-xl p-4 transition-all hover:border-nexus-accent/30 ${selected === job.job_id ? "border-nexus-accent/50 bg-nexus-accent/5" : ""}`}>
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="font-semibold text-white text-sm">{job.title}</div>
                      <div className="text-slate-400 text-xs mt-0.5">{job.company} · {job.location}</div>
                    </div>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-full border capitalize"
                      style={{ color: SENIORITY_COLOR[job.seniority] || "#94a3b8", borderColor: `${SENIORITY_COLOR[job.seniority] || "#94a3b8"}40` }}>
                      {job.seniority}
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {(job.tech_stack || []).map(t => (
                      <span key={t} className="text-[10px] bg-nexus-accent/10 text-nexus-accent/70 px-2 py-0.5 rounded font-mono">{t}</span>
                    ))}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* RIGHT COLUMN: JD detail + start form */}
          <div className="h-full overflow-y-auto pr-2 custom-scrollbar space-y-4">
            {jobDetail && (
              <div className="glass rounded-2xl p-5 space-y-4">
                <div>
                  <div className="text-xs text-nexus-accent/60 font-mono uppercase tracking-wider mb-1">Role Overview</div>
                  <h3 className="font-bold text-white">{jobDetail.title}</h3>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">{jobDetail.role_summary}</p>
                </div>

                <div>
                  <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-2">Required Qualifications</div>
                  <ul className="space-y-1">
                    {(jobDetail.required_qualifications || []).slice(0, 10).map((r, i) => (
                      <li key={i} className="flex items-start gap-2 text-xs text-slate-300">
                        <Star size={9} className="text-nexus-amber mt-0.5 flex-shrink-0" />{r}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Focus Areas */}
                <div>
                  <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-2">Interview Focus Areas</div>
                  <div className="flex flex-wrap gap-1.5">
                    {(jobDetail.interview_focus_areas || []).map(a => (
                      <span key={a} className="text-[10px] bg-nexus-purple/15 text-nexus-purple px-2 py-0.5 rounded font-mono">{a}</span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Start form - will scroll with the right column */}
            <div className="glass rounded-2xl p-5 space-y-4 nexus-glow">
              <div className="text-sm font-semibold text-white">Start Interview</div>
              <div>
                <label className="text-xs text-slate-400 uppercase tracking-wider mb-1.5 block">Candidate Name</label>
                <input type="text" value={name} onChange={e => setName(e.target.value)}
                  placeholder="e.g. Jane Doe"
                  className="w-full bg-nexus-bg border border-nexus-border rounded-lg px-4 py-3 text-white placeholder-slate-600 focus:outline-none focus:border-nexus-accent/40 text-sm" />
              </div>
              <button onClick={handleStart} disabled={loading || !selected || !name.trim()}
                className="w-full bg-nexus-accent text-nexus-bg font-bold py-3.5 rounded-xl flex items-center justify-center gap-2 hover:bg-nexus-accent/90 transition-all disabled:opacity-30 disabled:cursor-not-allowed">
                {loading ? "Starting..." : "Begin Interview"}
              </button>
              {error && <div className="text-xs text-red-400 mt-2">{error}</div>}
            </div>
          </div>

        </div>
      </main>
    </div>
  );
}

