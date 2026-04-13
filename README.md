# ⚡ NexusInterview v2 — Adaptive AI Interview Agent

> Candidates are evaluated against a **specific job description** — same benchmark for everyone.
> Difficulty adapts live using **Elo ratings**. Recruiters get a deep **JD-aligned scorecard**.

---

## 🏗️ Architecture

```
NexusInterview/
├── backend/
│   ├── app.py                        Flask + SocketIO server
│   ├── config.py
│   ├── agents/
│   │   └── interview_agent.py        LangGraph state machine + create_agent scoring agent
│   ├── tools/
│   │   ├── difficulty_engine.py      Elo-based adaptive difficulty
│   │   ├── knowledge_mapper.py       Topic classification
│   │   └── code_executor.py          Safe code runner
│   ├── data/
│   │   └── job_listings.py           LinkedIn-style JD store (mock + upload)
│   └── utils/
│       ├── logger.py                 StepLogger — numbered step-by-step tracing
│       └── agent_factory.py          Re-exports create_agent from langchain.agents
└── frontend/
    └── src/
        ├── App.jsx
        ├── components/
        │   ├── Setup.jsx              Job listing browser + candidate form
        │   ├── CandidateInterview.jsx Live interview UI
        │   ├── RecruiterDashboard.jsx Live monitoring
        │   ├── ScoreCard.jsx          Full results view
        │   ├── KnowledgeRadar.jsx     Recharts radar chart
        │   └── DifficultyMeter.jsx    Elo progress meter
        └── socket.js
```

---

## 🚀 Setup

### 1. Groq API Key
Get one free at https://console.groq.com

### 2. Backend
```bash
cd backend
cp .env.example .env          # add GROQ_API_KEY
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Backend: http://localhost:5000
Logs: `nexus_interview.log` (full step-by-step trace)

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:3000

---

## 🧠 How create_agent Is Used

```python
from langchain.agents import create_agent
from langchain.tools import tool

@tool
def score_answer(question: str, answer: str, difficulty: str) -> str:
    """Score the candidate answer 0-10 and return JSON with insights."""
    # ... calls ChatGroq, returns JSON string
    return json.dumps(result)

@tool
def check_deal_breakers(answer: str) -> str:
    """Check if answer triggers any JD deal-breakers."""
    return json.dumps({"triggered": []})

# create_agent: model + tools + system_prompt → compiled LangGraph
agent = create_agent(
    model=llm,                          # ChatGroq instance
    tools=[score_answer, check_deal_breakers],
    system_prompt="You are the NexusInterview scoring engine..."
)

# Invoke like any LangGraph — messages list in, messages list out
result = agent.invoke({"messages": [{"role": "user", "content": "Evaluate this answer..."}]})
final = result["messages"][-1].content
```

---

## 📊 JD-Driven Evaluation

Every candidate for `job_001` (Senior Frontend Engineer) gets:
- Questions targeting React, TypeScript, Testing, System Design
- Automatic deal-breaker detection (e.g., "No TypeScript experience")
- JD alignment score tracking which requirements were demonstrated

Companies can upload new JDs via `POST /api/jobs`:
```bash
curl -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{"title":"...", "company":"...", "role_summary":"...", "required_qualifications":[], "interview_focus_areas":[], "deal_breakers":[]}'
```

---

## 🐛 Debugging

Every action is logged with session ID and step number:
```
[09:14:22.341] INFO     | [abc12345] STEP 001 [FLOW] Init | candidate=Jane | job=job_001
[09:14:22.512] DEBUG    | [abc12345] STEP 002 [LLM]  Creating ChatGroq LLM
[09:14:22.601] INFO     | [abc12345] STEP 003 [FLOW] Building scoring agent with create_agent
[09:14:23.102] INFO     | [abc12345] STEP 004 [FLOW] create_agent returned — scoring LangGraph compiled
[09:14:28.441] INFO     | [abc12345] STEP 008 [TOOL] score_answer called diff=junior a_len=312
[09:14:29.203] INFO     | [abc12345] STEP 009 [SCORE] Scored score=7.5 depth=deep
```

To trace a bug: `grep "abc12345" nexus_interview.log`
