import { useState } from "react";
import Setup from "./components/Setup";
import CandidateInterview from "./components/CandidateInterview";
import RecruiterDashboard from "./components/RecruiterDashboard";
import ScoreCard from "./components/ScoreCard";

export default function App() {
  const [view, setView] = useState("home");
  const [sessionId, setSessionId] = useState(null);
  const [scorecard, setScorecard] = useState(null);

  if (view === "candidate" && sessionId)
    return <CandidateInterview sessionId={sessionId} onComplete={(sc) => { setScorecard(sc); setView("scorecard"); }} onExit={() => setView("home")} />;
  if (view === "recruiter")
    return <RecruiterDashboard onBack={() => setView("home")} />;
  if (view === "scorecard" && scorecard)
    return <ScoreCard scorecard={scorecard} onBack={() => setView("home")} />;

  return <Setup onStart={(sid) => { setSessionId(sid); setView("candidate"); }} onRecruiter={() => setView("recruiter")} />;
}
