import { useState, useEffect, useRef } from "react";
import { Send, Code2, MessageSquare, X, Zap, Clock, AlertTriangle } from "lucide-react";
import { getSocket } from "../socket";
import DifficultyMeter from "./DifficultyMeter";
import KnowledgeRadar from "./KnowledgeRadar";

const PHASE_LABEL = {
  warmup: { text: "Warm-Up", color: "#22c55e" },
  technical: { text: "Technical", color: "#00d4ff" },
  code_challenge: { text: "Code Challenge ⚡", color: "#7c3aed" },
  behavioral: { text: "Behavioral", color: "#fbbf24" },
  deep_dive: { text: "Deep Dive 🔍", color: "#f97316" },
  wrap_up: { text: "Wrap-Up", color: "#94a3b8" },
};

export default function CandidateInterview({ sessionId, onComplete, onExit }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [code, setCode] = useState("# Write your solution here\n\n");
  const [isCode, setIsCode] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [connected, setConnected] = useState(false);
  const [done, setDone] = useState(false);
  const [phase, setPhase] = useState("warmup");
  const [elo, setElo] = useState(1200);
  const [qCount, setQCount] = useState(0);
  const [knowledgeMap, setKnowledgeMap] = useState({});
  const [elapsed, setElapsed] = useState(0);
  const [dealBreakers, setDealBreakers] = useState([]);
  const [jobTitle, setJobTitle] = useState("");
  const [company, setCompany] = useState("");

  const bottomRef = useRef(null);
  const socketRef = useRef(null);
  const hasJoined = useRef(false); 

  useEffect(() => {
    const socket = getSocket();
    socketRef.current = socket;

    // 1. Setup all listeners
    socket.on("connect", () => setConnected(true));
    socket.on("disconnect", () => setConnected(false));
    socket.on("interview_message", d => {
      setThinking(false);
      addMsg("ai", d.message, d.phase);
      setPhase(d.phase); setElo(d.elo || 1200); setQCount(d.questionsAsked || 0);
      if (d.jobTitle) setJobTitle(d.jobTitle);
      if (d.company) setCompany(d.company);
    });
    socket.on("interview_update", d => {
      setThinking(false);
      addMsg("ai", d.message, d.phase);
      setPhase(d.phase); setElo(d.elo || 1200); setQCount(d.questionsAsked || 0);
      if (d.knowledgeMap) setKnowledgeMap(d.knowledgeMap);
      if (d.dealBreakerFlags?.length) setDealBreakers(d.dealBreakerFlags);
      if (d.phase === "code_challenge") setIsCode(true); else setIsCode(false);
      if (d.isComplete) setDone(true);
    });
    socket.on("ai_thinking", d => setThinking(d.thinking));
    socket.on("interview_complete", d => { setTimeout(() => onComplete(d.scorecard), 1200); });
    socket.on("error", d => { setThinking(false); addMsg("system", `⚠ ${d.message}`); });

    // 2. Start the timer
    const timer = setInterval(() => setElapsed(e => e + 1), 1000);

    // 3. ONLY JOIN ONCE (The Guard)
    if (!hasJoined.current) {
        socket.emit("join_interview", { sessionId });
        hasJoined.current = true;
    }

    return () => { 
        clearInterval(timer); 
        socket.off("connect"); 
        socket.off("disconnect"); 
        socket.off("interview_message"); 
        socket.off("interview_update"); 
        socket.off("ai_thinking"); 
        socket.off("interview_complete"); 
        socket.off("error"); 
    };
  }, [sessionId]);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, thinking]);

  const addMsg = (role, content, p) => setMessages(prev => [...prev, { role, content, phase: p, id: Date.now() + Math.random() }]);

  const send = () => {
    const answer = isCode ? code : input.trim();
    if (!answer || thinking || done) return;
    addMsg("human", isCode ? `\`\`\`\n${answer}\n\`\`\`` : answer);
    setInput("");
    socketRef.current.emit("candidate_answer", { sessionId, answer, type: isCode ? "code" : "text" });
    setThinking(true);
  };

  const fmt = s => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  const phaseInfo = PHASE_LABEL[phase] || PHASE_LABEL.technical;

return (
    // FIX 1: Changed min-h-screen to h-screen and added overflow-hidden to lock the page
    <div className="h-screen bg-nexus-bg flex flex-col overflow-hidden">
      
      {/* Top bar (Stays fixed at top) */}
      <header className="border-b border-nexus-border px-5 py-3 flex items-center justify-between glass shrink-0 z-10">
        <div className="flex items-center gap-3">
          <div className={`w-2 h-2 rounded-full ${connected ? "bg-nexus-green animate-pulse" : "bg-red-500"}`} />
          <span className="text-xs text-slate-400 font-mono">{connected ? "LIVE" : "CONNECTING"}</span>
          <div className="text-xs font-mono px-2.5 py-1 rounded-full border" style={{ color: phaseInfo.color, borderColor: `${phaseInfo.color}40` }}>
            {phaseInfo.text}
          </div>
        </div>
        <div className="text-sm font-semibold text-nexus-accent font-mono">
          {jobTitle ? `${jobTitle} @ ${company}` : "NexusInterview"}
        </div>
        <div className="flex items-center gap-4">
          <span className="text-xs text-slate-500 font-mono flex items-center gap-1"><Clock size={10} />{fmt(elapsed)}</span>
          <button onClick={onExit} className="text-slate-600 hover:text-slate-300"><X size={15} /></button>
        </div>
      </header>

      {/* Deal-breaker banner */}
      {dealBreakers.length > 0 && (
        <div className="bg-red-500/10 border-b border-red-500/30 px-5 py-2 flex items-center gap-2 shrink-0">
          <AlertTriangle size={12} className="text-red-400" />
          <span className="text-xs text-red-400">Deal-breaker flagged: {dealBreakers[dealBreakers.length - 1]}</span>
        </div>
      )}

      {/* Main Content Area (Takes remaining height) */}
      <div className="flex flex-1 overflow-hidden">
        
        {/* LEFT/CENTER: Chat & Input (Scrolls internally) */}
        <div className="flex-1 flex flex-col overflow-hidden">
          
          {/* Chat History - This is the part that scrolls */}
          <div className="flex-1 overflow-y-auto p-5 space-y-4 custom-scrollbar">
            {messages.map(msg => (
              <div key={msg.id} className={`flex ${msg.role === "human" ? "justify-end" : "justify-start"}`}>
                {msg.role === "ai" && (
                  <div className="w-7 h-7 rounded-lg bg-nexus-accent/20 flex items-center justify-center mr-2.5 mt-0.5 flex-shrink-0">
                    <Zap size={11} className="text-nexus-accent" />
                  </div>
                )}
                <div className={`max-w-2xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  msg.role === "human" ? "bg-nexus-accent/15 border border-nexus-accent/20 text-white ml-10"
                  : msg.role === "system" ? "bg-red-500/10 border border-red-500/20 text-red-400 text-xs"
                  : "glass text-slate-200"
                }`}>
                  {msg.content.startsWith("```")
                    ? <pre className="code-font text-nexus-green text-xs leading-relaxed overflow-x-auto bg-nexus-bg rounded-lg p-3">{msg.content.replace(/```\w*\n?|```/g, "").trim()}</pre>
                    : <span className="whitespace-pre-wrap">{msg.content}</span>}
                </div>
              </div>
            ))}
            {thinking && (
              <div className="flex justify-start">
                <div className="w-7 h-7 rounded-lg bg-nexus-accent/20 flex items-center justify-center mr-2.5 mt-0.5">
                  <Zap size={11} className="text-nexus-accent animate-pulse" />
                </div>
                <div className="glass rounded-2xl px-4 py-3 flex items-center gap-2">
                  {[0,1,2].map(i => <div key={i} className="w-1.5 h-1.5 bg-nexus-accent/60 rounded-full animate-bounce" style={{ animationDelay: `${i*0.15}s` }} />)}
                  <span className="text-xs text-slate-500 ml-1 font-mono">Analyzing...</span>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input Area (Stays pinned to bottom of chat area) */}
          <div className="border-t border-nexus-border p-4 shrink-0 glass">
            <div className="flex gap-2 mb-3">
              {[["text", <MessageSquare size={10} />, "Text Answer", false], ["code", <Code2 size={10} />, "Code Editor", true]].map(([id, icon, label, codeMode]) => (
                <button key={id} onClick={() => setIsCode(codeMode)}
                  className={`flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg transition-all ${isCode === codeMode ? (codeMode ? "bg-nexus-purple/30 text-nexus-purple" : "bg-nexus-accent/20 text-nexus-accent") : "text-slate-500 hover:text-slate-300"}`}>
                  {icon} {label}
                </button>
              ))}
            </div>

            {isCode
              ? <textarea value={code} onChange={e => setCode(e.target.value)} rows={8}
                  className="w-full code-font text-nexus-green text-xs bg-nexus-bg border border-nexus-border rounded-xl p-4 focus:outline-none focus:border-nexus-purple/40 leading-relaxed custom-scrollbar"
                  disabled={done} />
              : <textarea value={input} onChange={e => setInput(e.target.value)}
                  onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }}
                  placeholder={done ? "Generating scorecard..." : "Type your answer... (Enter to send)"}
                  rows={3} disabled={done || thinking}
                  className="w-full bg-nexus-bg border border-nexus-border rounded-xl px-4 py-3 text-white placeholder-slate-600 focus:outline-none focus:border-nexus-accent/40 text-sm disabled:opacity-40 custom-scrollbar" />
            }

            <div className="flex justify-between items-center mt-3">
              <span className="text-xs text-slate-600 font-mono">{done ? "✅ Complete" : thinking ? "🤖 Thinking..." : "Ready"}</span>
              <button onClick={send} disabled={thinking || done || (!isCode && !input.trim()) || (isCode && !code.trim())}
                className="flex items-center gap-2 bg-nexus-accent text-nexus-bg font-bold text-sm px-5 py-2.5 rounded-xl disabled:opacity-30 hover:bg-nexus-accent/90 transition-all">
                Submit <Send size={13} />
              </button>
            </div>
          </div>
        </div>

        {/* RIGHT: Sidebar (Scrolls internally) */}
        {/* FIX 2: Added h-full to the sidebar to ensure it locks to parent height */}
        <div className="w-68 border-l border-nexus-border p-4 space-y-4 overflow-y-auto hidden lg:block h-full custom-scrollbar" style={{ width: "270px" }}>
          <DifficultyMeter elo={elo} questionsAsked={qCount} />
          <div className="glass rounded-xl p-4">
            <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-2">Knowledge Map</div>
            <KnowledgeRadar knowledgeMap={knowledgeMap} />
          </div>
          <div className="glass rounded-xl p-4 space-y-2 font-mono text-xs text-slate-500">
            <div className="flex justify-between"><span>Session</span><span className="text-slate-400">{sessionId.slice(0, 8)}...</span></div>
            <div className="flex justify-between"><span>Phase</span><span style={{ color: phaseInfo.color }}>{phaseInfo.text}</span></div>
            <div className="flex justify-between"><span>Questions</span><span className="text-nexus-accent">{qCount}/12</span></div>
            <div className="flex justify-between"><span>Time</span><span>{fmt(elapsed)}</span></div>
          </div>
        </div>

      </div>
    </div>
  );
}
