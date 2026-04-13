"""
NexusInterview — Interview Orchestrator v2
==========================================
Uses:
  - create_agent(model, tools, system_prompt) from langchain.agents  ← correct v1 API
  - @tool decorator from langchain.tools for all tools
  - LangGraph for the interview state machine
  - ChatGroq for all LLM calls

create_agent returns a compiled LangGraph graph.
Invoke: agent.invoke({"messages": [{"role":"user","content":"..."}]})
Final answer: result["messages"][-1].content
"""

import json
from typing import TypedDict, List, Optional, Dict, Any

from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END

from utils.logger import StepLogger
from tools.difficulty_engine import DifficultyEngine
from tools.knowledge_mapper import KnowledgeMapper
from data.job_listings import format_jd_for_prompt
from config import GROQ_API_KEY, MAX_QUESTIONS, CODE_CHALLENGE_AT, BEHAVIORAL_AT


# ── State ─────────────────────────────────────────────────────────────────────

class InterviewState(TypedDict):
    candidate_name: str
    job: dict
    session_id: str
    messages: List[Dict[str, str]]
    current_difficulty: float
    elo_rating: float
    topics_covered: List[str]
    topic_scores: Dict[str, float]
    questions_asked: int
    current_phase: str
    pending_question: str
    last_answer: str
    last_score: float
    code_challenges_done: int
    behavioral_done: bool
    knowledge_gaps: List[str]
    strengths: List[str]
    deal_breaker_flags: List[str]
    jd_requirements_met: List[str]
    jd_requirements_missed: List[str]
    final_scorecard: Optional[Dict]
    is_complete: bool
    knowledge_map: Dict[str, Any]
    cognitive_signals: List[str]


# ── Orchestrator ───────────────────────────────────────────────────────────────

class InterviewOrchestrator:

    def __init__(self, candidate_name: str, job: dict, session_id: str):
        self.candidate_name = candidate_name
        self.job = job
        self.session_id = session_id
        self.log = StepLogger(session_id)

        self.log.step(f"Init | candidate={candidate_name} | job={job['job_id']} | {job['title']}")

        # ChatGroq — the only LLM used throughout
        self.log.step("Creating ChatGroq LLM (llama-3.3-70b-versatile)")
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model="llama-3.3-70b-versatile",
            temperature=0.7,
        )

        self.log.step("Creating sub-tools: DifficultyEngine, KnowledgeMapper")
        self.difficulty = DifficultyEngine()
        self.mapper = KnowledgeMapper(job.get("interview_focus_areas", []))
        self.jd_prompt = format_jd_for_prompt(job)

        # Shared result buckets written into by @tool functions
        self._score_result: Dict = {}
        self._req_result: Dict = {}

        # Build scoring agent via create_agent
        self.log.step("Building scoring agent with create_agent")
        self._scoring_agent = self._build_scoring_agent()
        self.log.step("Scoring agent ready")

        # LangGraph interview state machine
        self.log.step("Compiling LangGraph state machine")
        self.graph = self._build_graph()
        self.log.step("LangGraph ready")

        self.state: InterviewState = {
            "candidate_name": candidate_name,
            "job": job,
            "session_id": session_id,
            "messages": [],
            "current_difficulty": 0.25,
            "elo_rating": 1200.0,
            "topics_covered": [],
            "topic_scores": {},
            "questions_asked": 0,
            "current_phase": "warmup",
            "pending_question": "",
            "last_answer": "",
            "last_score": 0.0,
            "code_challenges_done": 0,
            "behavioral_done": False,
            "knowledge_gaps": [],
            "strengths": [],
            "deal_breaker_flags": [],
            "jd_requirements_met": [],
            "jd_requirements_missed": [],
            "final_scorecard": None,
            "is_complete": False,
            "knowledge_map": {},
            "cognitive_signals": [],
        }
        self.log.step("State initialized — ready to start")

    # ── Scoring Agent: create_agent + @tool ───────────────────────────────────

    def _build_scoring_agent(self):
        """
        Correct create_agent usage:
          @tool decorates plain Python functions
          create_agent(model=llm, tools=[...], system_prompt="...")
          returns a compiled LangGraph — invoke with {"messages": [...]}
        """
        llm = self.llm
        score_bucket = self._score_result
        req_bucket = self._req_result
        log = self.log
        job = self.job

        @tool
        def score_answer(question: str, answer: str, difficulty: str) -> str:
            """Score a candidate's interview answer from 0-10 and extract depth, cognitive style, JD alignment, gaps."""
            log.tool("score_answer called", diff=difficulty, a_len=len(answer))
            reqs = "\n".join(f"- {r}" for r in job.get("required_qualifications", [])[:5])
            prompt = (
                f"Senior {job['title']} engineer scoring an interview answer.\n\n"
                f"Question ({difficulty}): {question}\nAnswer: {answer}\n\n"
                f"Job requirements:\n{reqs}\n\n"
                "Return ONLY valid JSON:\n"
                '{"score":<float 0-10>,"depth":"<surface|moderate|deep|expert>",'
                '"cognitive_style":"<first_principles|pattern_matching|memorized|creative|confused>",'
                '"positive_signals":["<signal>"],'
                '"gaps_detected":["<gap>"],'
                '"jd_reqs_shown":["<requirement clearly demonstrated>"],'
                '"jd_reqs_missing":["<requirement not shown>"]}'
            )
            log.llm("LLM: score_answer")
            resp = llm.invoke([HumanMessage(content=prompt)])
            raw = resp.content.strip().replace("```json", "").replace("```", "").strip()
            try:
                result = json.loads(raw)
                score_bucket.clear()
                score_bucket.update(result)
                log.score("Scored", score=result.get("score"), depth=result.get("depth"))
                return json.dumps(result)
            except Exception as e:
                log.error("score_answer JSON parse error", exc=e)
                fallback = {"score": 5.0, "depth": "moderate", "cognitive_style": "unknown",
                            "positive_signals": [], "gaps_detected": [],
                            "jd_reqs_shown": [], "jd_reqs_missing": []}
                score_bucket.clear()
                score_bucket.update(fallback)
                return json.dumps(fallback)

        @tool
        def check_deal_breakers(answer: str) -> str:
            """Check if the answer triggers any deal-breaker criteria from the job description. Returns triggered list."""
            log.tool("check_deal_breakers called", a_len=len(answer))
            breakers = job.get("deal_breakers", [])
            if not breakers:
                req_bucket.clear()
                req_bucket.update({"triggered": []})
                return json.dumps({"triggered": []})
            breaker_str = "\n".join(f"- {b}" for b in breakers)
            prompt = (
                f"Check this interview answer for deal-breakers for the {job['title']} role.\n\n"
                f"Answer: {answer}\n\nDeal-breakers:\n{breaker_str}\n\n"
                'Return ONLY valid JSON: {"triggered":["<deal-breaker text if clearly failed — empty list if none>"]}'
            )
            log.llm("LLM: check_deal_breakers")
            resp = llm.invoke([HumanMessage(content=prompt)])
            raw = resp.content.strip().replace("```json", "").replace("```", "").strip()
            try:
                result = json.loads(raw)
                req_bucket.clear()
                req_bucket.update(result)
                if result.get("triggered"):
                    log.warn("Deal-breakers triggered", items=result["triggered"])
                return json.dumps(result)
            except Exception as e:
                log.error("check_deal_breakers parse error", exc=e)
                req_bucket.clear()
                req_bucket.update({"triggered": []})
                return json.dumps({"triggered": []})

        # create_agent: model, tools list, system_prompt — that's it
        self.log.step("Calling create_agent(model=llm, tools=[score_answer, check_deal_breakers])")
        agent = create_agent(
            model=llm,
            tools=[score_answer, check_deal_breakers],
            system_prompt=(
                f"You are the NexusInterview scoring engine for {job['title']} at {job['company']}. "
                "When given an interview answer: "
                "1. Call score_answer with the question, answer, and difficulty. "
                "2. Then call check_deal_breakers with just the answer. "
                "3. Report both results briefly."
            ),
        )
        self.log.step("create_agent returned — scoring LangGraph agent compiled")
        return agent

    def _run_scoring_agent(self, question: str, answer: str, difficulty: str):
        """Run scoring agent. Results land in self._score_result and self._req_result."""
        self.log.step("Running scoring agent")
        self._score_result.clear()
        self._req_result.clear()
        try:
            self._scoring_agent.invoke({
                "messages": [{
                    "role": "user",
                    "content": (
                        f"Evaluate this answer.\n"
                        f"Question: {question}\nAnswer: {answer}\nDifficulty: {difficulty}\n\n"
                        "First call score_answer, then call check_deal_breakers."
                    )
                }]
            })
            self.log.step("Scoring agent completed OK")
        except Exception as e:
            self.log.error("Scoring agent failed — using defaults", exc=e)
            self._score_result.update({"score": 5.0, "depth": "moderate",
                                       "cognitive_style": "unknown",
                                       "positive_signals": [], "gaps_detected": [],
                                       "jd_reqs_shown": [], "jd_reqs_missing": []})
            self._req_result.update({"triggered": []})

    # ── LangGraph Nodes ────────────────────────────────────────────────────────

    def _warmup_node(self, state: InterviewState) -> InterviewState:
        self.log.step("NODE: warmup")
        job = state["job"]
        prompt = (
            f"You are NexusInterview AI, starting a technical interview.\n"
            f"Candidate: {state['candidate_name']} | Role: {job['title']} @ {job['company']}\n\n"
            f"{self.jd_prompt}\n\n"
            "Write a warm, professional opening (under 120 words):\n"
            "1. Welcome the candidate by name\n"
            "2. State the role and company\n"
            "3. Explain questions adapt to their answers\n"
            f"4. Ask an opener about their experience with: {', '.join(job.get('tech_stack', [])[:3])}"
        )
        self.log.llm("LLM: warmup")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        state["current_phase"] = "warmup"
        state["pending_question"] = resp.content
        state["messages"].append({"role": "assistant", "content": resp.content})
        self.log.step("NODE: warmup done")
        return state

    def _evaluate_node(self, state: InterviewState) -> InterviewState:
        if not state["last_answer"]:
            self.log.warn("evaluate_node: empty answer — skipping")
            return state

        self.log.step("NODE: evaluate_answer", q_num=state["questions_asked"] + 1)
        diff_label = self.difficulty.get_label(state["elo_rating"])

        self._run_scoring_agent(state["pending_question"], state["last_answer"], diff_label)

        score = float(self._score_result.get("score", 5.0))
        state["last_score"] = score
        state["questions_asked"] += 1

        old_elo = state["elo_rating"]
        state["elo_rating"] = self.difficulty.update_elo(old_elo, score)
        state["current_difficulty"] = self.difficulty.get_difficulty(state["elo_rating"])

        topic = self.mapper.classify(state["pending_question"])
        if topic:
            prev = state["topic_scores"].get(topic, score)
            state["topic_scores"][topic] = round((prev + score) / 2, 2)
            if topic not in state["topics_covered"]:
                state["topics_covered"].append(topic)

        for r in self._score_result.get("jd_reqs_shown", []):
            if r and r not in state["jd_requirements_met"]:
                state["jd_requirements_met"].append(r)
        for r in self._score_result.get("jd_reqs_missing", []):
            if r and r not in state["jd_requirements_missed"]:
                state["jd_requirements_missed"].append(r)
        for b in self._req_result.get("triggered", []):
            if b and b not in state["deal_breaker_flags"]:
                state["deal_breaker_flags"].append(b)

        for g in self._score_result.get("gaps_detected", []):
            if g and g not in state["knowledge_gaps"]:
                state["knowledge_gaps"].append(g)
        if score >= 7.0:
            for s in self._score_result.get("positive_signals", []):
                if s and s not in state["strengths"]:
                    state["strengths"].append(s)

        cog = self._score_result.get("cognitive_style", "")
        if cog and cog not in state["cognitive_signals"]:
            state["cognitive_signals"].append(cog)

        state["knowledge_map"] = self.mapper.get_radar_data(state["topic_scores"])

        self.log.state("After evaluate",
                       score=score, elo=f"{old_elo:.0f}→{state['elo_rating']:.0f}",
                       topic=topic, q=state["questions_asked"],
                       reqs_met=len(state["jd_requirements_met"]),
                       deal_breakers=state["deal_breaker_flags"])
        return state

    def _adaptive_question_node(self, state: InterviewState) -> InterviewState:
        diff_label = self.difficulty.get_label(state["elo_rating"])
        covered = state["topics_covered"]
        missed_reqs = state["jd_requirements_missed"][-2:]
        job = state["job"]
        
        # 1. Grab the last few messages to give the LLM conversational memory
        chat_history = ""
        for msg in state["messages"][-3:]:
            role = "Interviewer" if msg["role"] == "assistant" else "Candidate"
            chat_history += f"{role}: {msg['content']}\n"

        self.log.step("NODE: adaptive_question", diff=diff_label)

        prompt = (
            f"You are a highly empathetic, conversational Senior Engineering Interviewer at {job['company']}.\n"
            f"You are interviewing {state['candidate_name']} for the {job['title']} role.\n\n"
            f"=== RECENT CONVERSATION ===\n{chat_history}\n\n"
            f"=== CANDIDATE PROFILE ===\n"
            f"Score on last answer: {state['last_score']}/10\n"
            f"Strengths identified so far: {', '.join(state['strengths'][-2:]) or 'None yet'}\n"
            f"Gaps identified so far: {', '.join(state['knowledge_gaps'][-2:]) or 'None yet'}\n\n"
            f"=== INSTRUCTIONS ===\n"
            f"1. Read the Candidate's last answer. If they asked a question, answer it briefly.\n"
            f"2. React like a human: Acknowledge their response naturally (e.g., validate a good point they made, or reassure them if they admitted they lack experience in a tool).\n"
            f"3. Smoothly transition into ONE new technical question.\n"
            f"4. The new question must be at a {diff_label} difficulty level.\n"
            f"5. Focus the question on: {', '.join(missed_reqs) or 'any remaining JD requirement'}.\n"
            f"6. Do NOT repeat these topics: {', '.join(covered)}.\n\n"
            f"Keep your response under 150 words. Do not sound robotic. Return only your conversational reply."
        )
        
        self.log.llm("LLM: adaptive_question")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        q = resp.content.strip()
        state["pending_question"] = q
        state["current_phase"] = "technical"
        state["messages"].append({"role": "assistant", "content": q})
        return state

    def _code_challenge_node(self, state: InterviewState) -> InterviewState:
        diff_label = self.difficulty.get_label(state["elo_rating"])
        job = state["job"]
        self.log.step("NODE: code_challenge", diff=diff_label)
        prompt = (
            f"Generate a coding challenge for a {job['title']} at {diff_label} level.\n"
            f"Tech stack: {', '.join(job.get('tech_stack', [])[:4])}\n"
            "Solvable in 10-15 mins. Tests real engineering thinking.\n\n"
            "Format:\n⚡ CODING CHALLENGE\n[problem]\n\n📥 Input:\n[format]\n\n"
            "📤 Output:\n[format]\n\n💡 Example:\nInput: [ex]\nOutput: [ex]\n\n⚠️ Constraints:\n[constraints]"
        )
        self.log.llm("LLM: code_challenge")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        state["pending_question"] = resp.content
        state["current_phase"] = "code_challenge"
        state["code_challenges_done"] += 1
        msg = f"⚡ Live coding challenge! 15 minutes. Use the code editor.\n\n{resp.content}"
        state["messages"].append({"role": "assistant", "content": msg})
        self.log.step("code_challenge done")
        return state

    def _behavioral_node(self, state: InterviewState) -> InterviewState:
        job = state["job"]
        self.log.step("NODE: behavioral")
        
        last_answer = state["messages"][-1]["content"] if state["messages"] else ""

        prompt = (
            f"You are a human interviewer. The candidate just said: '{last_answer}'.\n"
            f"Acknowledge their answer briefly, then smoothly say you want to shift gears to talk about their real-world experience.\n"
            f"Ask ONE behavioral (STAR-method) question relevant to a {job['title']} working with {', '.join(job.get('tech_stack', [])[:3])}.\n"
            "Keep it conversational. Return ONLY your response."
        )
        self.log.llm("LLM: behavioral")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        q = resp.content.strip()
        state["pending_question"] = q
        state["current_phase"] = "behavioral"
        state["behavioral_done"] = True
        state["messages"].append({"role": "assistant", "content": q})
        return state

    def _deep_dive_node(self, state: InterviewState) -> InterviewState:
        gap = state["knowledge_gaps"][-1] if state["knowledge_gaps"] else "core fundamentals"
        self.log.step("NODE: deep_dive", gap=gap)
        
        last_answer = state["messages"][-1]["content"] if state["messages"] else ""

        prompt = (
            f"You are a friendly interviewer. The candidate ({state['candidate_name']}) struggled a bit with their last answer: '{last_answer}'.\n"
            f"They showed a gap in: '{gap}'.\n\n"
            "Respond naturally. Reassure them that it's completely okay not to know everything. "
            "Then, ask a slightly easier, foundational follow-up question in the same area to give them a chance to shine and recover. "
            "Return ONLY your conversational reply."
        )
        self.log.llm("LLM: deep_dive")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        q = resp.content.strip()
        state["pending_question"] = q
        state["current_phase"] = "deep_dive"
        state["messages"].append({"role": "assistant", "content": q})
        return state


    def _wrap_up_node(self, state: InterviewState) -> InterviewState:
        self.log.step("NODE: wrap_up")
        state["current_phase"] = "wrap_up"
        msg = (
            "We're wrapping up — you've done a great job! 🎉\n\n"
            "Anything you'd like to add or clarify? "
            "Any questions about the role or team?"
        )
        state["pending_question"] = msg
        state["messages"].append({"role": "assistant", "content": msg})
        return state

    def _scorecard_node(self, state: InterviewState) -> InterviewState:
        self.log.step("NODE: scorecard", q=state["questions_asked"], elo=f"{state['elo_rating']:.0f}")
        job = state["job"]
        prompt = (
            f"Complete recruiter scorecard for this interview.\n\n"
            f"Candidate: {state['candidate_name']} | Role: {job['title']} @ {job['company']}\n"
            f"Questions: {state['questions_asked']} | Elo: {state['elo_rating']:.0f} | "
            f"Difficulty reached: {self.difficulty.get_label(state['elo_rating'])}\n"
            f"Topic scores: {json.dumps(state['topic_scores'])}\n"
            f"JD requirements met: {json.dumps(state['jd_requirements_met'])}\n"
            f"JD requirements missed: {json.dumps(state['jd_requirements_missed'])}\n"
            f"Deal-breakers triggered: {json.dumps(state['deal_breaker_flags'])}\n"
            f"Strengths: {json.dumps(state['strengths'][:5])}\n"
            f"Gaps: {json.dumps(state['knowledge_gaps'][:5])}\n"
            f"Cognitive styles: {json.dumps(state['cognitive_signals'])}\n\n"
            f"JOB:\n{self.jd_prompt}\n\n"
            "Return ONLY valid JSON (no markdown):\n"
            '{"overall_score":<0-100>,"technical_score":<0-100>,"communication_score":<0-100>,'
            '"problem_solving_score":<0-100>,"adaptability_score":<0-100>,"jd_alignment_score":<0-100>,'
            '"hire_recommendation":"<strong_hire|hire|consider|no_hire>","hire_confidence":"<high|medium|low>",'
            '"seniority_match":"<above_level|right_level|below_level>",'
            '"top_strengths":["<str>","<str>","<str>"],"critical_gaps":["<str>","<str>"],'
            '"deal_breaker_assessment":"<none triggered OR triggered: list>",'
            '"role_fit_summary":"<2-3 sentences>","interview_narrative":"<3-4 sentences>",'
            '"green_flags":["<flag>"],"red_flags":[],'
            '"suggested_follow_up_questions":["<q>","<q>"],'
            '"topic_breakdown":{<"topic":"score 0-100">}}'
        )
        self.log.llm("LLM: scorecard")
        resp = self.llm.invoke([HumanMessage(content=prompt)])
        raw = resp.content.strip().replace("```json", "").replace("```", "").strip()
        try:
            scorecard = json.loads(raw)
            self.log.step("Scorecard OK", rec=scorecard.get("hire_recommendation"))
        except Exception as e:
            self.log.error("Scorecard JSON parse failed", exc=e)
            scorecard = {
                "overall_score": 60, "technical_score": 60, "communication_score": 60,
                "problem_solving_score": 60, "adaptability_score": 60, "jd_alignment_score": 50,
                "hire_recommendation": "consider", "hire_confidence": "low",
                "seniority_match": "right_level", "interview_narrative": "Manual review recommended.",
                "role_fit_summary": "Analysis unavailable.", "deal_breaker_assessment": "Unknown",
                "top_strengths": [], "critical_gaps": [], "green_flags": [], "red_flags": [],
                "suggested_follow_up_questions": [], "topic_breakdown": {},
            }
        scorecard.update({
            "candidate_name": state["candidate_name"],
            "job_id": job["job_id"], "job_title": job["title"], "company": job["company"],
            "elo_rating": round(state["elo_rating"]),
            "difficulty_reached": self.difficulty.get_label(state["elo_rating"]),
            "questions_asked": state["questions_asked"],
            "topics_covered": state["topics_covered"],
            "knowledge_map": state["knowledge_map"],
            "cognitive_signals": state["cognitive_signals"],
            "deal_breaker_flags": state["deal_breaker_flags"],
            "jd_requirements_met": state["jd_requirements_met"],
            "jd_requirements_missed": state["jd_requirements_missed"],
        })
        state["final_scorecard"] = scorecard
        state["is_complete"] = True
        self.log.complete("Interview complete — scorecard stored")
        return state

    # ── Routing ────────────────────────────────────────────────────────────────

    def _route(self, state: InterviewState) -> str:
        n = state["questions_asked"]
        score = state["last_score"]
        if n >= MAX_QUESTIONS:
            route = "wrap_up"
        elif n in CODE_CHALLENGE_AT and state["code_challenges_done"] == 0:
            route = "code_challenge"
        elif n in BEHAVIORAL_AT and not state["behavioral_done"]:
            route = "behavioral"
        elif score < 3.5 and n > 1:
            route = "deep_dive"
        else:
            route = "adaptive_question"
        self.log.state(f"Route → {route}", q=n, score=score)
        return route

    def _build_graph(self) -> StateGraph:
        g = StateGraph(InterviewState)
        for name, fn in [
            ("warmup", self._warmup_node),
            ("evaluate", self._evaluate_node),
            ("adaptive_question", self._adaptive_question_node),
            ("code_challenge", self._code_challenge_node),
            ("behavioral", self._behavioral_node),
            ("deep_dive", self._deep_dive_node),
            ("wrap_up", self._wrap_up_node),
            ("scorecard", self._scorecard_node),
        ]:
            g.add_node(name, fn)

        g.set_entry_point("warmup")
        g.add_edge("warmup", END)

        g.add_conditional_edges("evaluate", self._route, {
            "adaptive_question": "adaptive_question",
            "code_challenge": "code_challenge",
            "behavioral": "behavioral",
            "deep_dive": "deep_dive",
            "wrap_up": "wrap_up",
        })
        for node in ["adaptive_question", "code_challenge", "behavioral", "deep_dive"]:
            g.add_edge(node, END)
        g.add_edge("wrap_up", "scorecard")
        g.add_edge("scorecard", END)
        return g

    # ── Public API ─────────────────────────────────────────────────────────────

    def start(self) -> dict:
        self.log.step("PUBLIC: start()")
        
        # FIX: If we already have messages, don't run warmup again!
        if len(self.state["messages"]) > 0:
            self.log.step("Interview already started, returning existing greeting")
        else:
            # Only run this if the chat is empty
            self.state = self._warmup_node(self.state)
        
        return {
            "message": self.state["messages"][-1]["content"],
            "phase": self.state["current_phase"],
            "difficulty": self.state["current_difficulty"],
            "elo": self.state["elo_rating"],
        }


    def process_answer(self, answer: str, answer_type: str = "text") -> dict:
        self.log.step("PUBLIC: process_answer()", type=answer_type, len=len(answer))
        self.state["last_answer"] = answer
        self.state["messages"].append({"role": "human", "content": answer})
        self.state = self._evaluate_node(self.state)

        route = self._route(self.state)
        is_complete = False
        if route == "wrap_up":
            self.state = self._wrap_up_node(self.state)
            is_complete = self.state["questions_asked"] >= MAX_QUESTIONS - 1
        elif route == "code_challenge":
            self.state = self._code_challenge_node(self.state)
        elif route == "behavioral":
            self.state = self._behavioral_node(self.state)
        elif route == "deep_dive":
            self.state = self._deep_dive_node(self.state)
        else:
            self.state = self._adaptive_question_node(self.state)

        return {
            "message": self.state["messages"][-1]["content"],
            "phase": self.state["current_phase"],
            "difficulty": self.state["current_difficulty"],
            "elo": round(self.state["elo_rating"]),
            "score": self.state["last_score"],
            "knowledge_map": self.state["knowledge_map"],
            "is_complete": is_complete,
            "jd_requirements_met": len(self.state["jd_requirements_met"]),
            "deal_breaker_flags": self.state["deal_breaker_flags"],
        }

    def get_scorecard(self) -> dict:
        if not self.state["final_scorecard"]:
            self.log.step("get_scorecard: generating now")
            self.state = self._scorecard_node(self.state)
        return self.state["final_scorecard"]
