"""
NexusInterview — Flask Backend
Real-time interview via WebSockets.
Step-by-step logging throughout.
"""

import uuid
from datetime import datetime

from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit, join_room
from flask_cors import CORS

from agents.interview_agent import InterviewOrchestrator
from data.job_listings import get_all_jobs, get_job, add_job
from config import SECRET_KEY, DEBUG
from utils.logger import get_logger, StepLogger

logger = get_logger("nexus.app")

app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
CORS(app, origins="*")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

active_sessions: dict = {}
orchestrators: dict = {}


# ── REST ──────────────────────────────────────────────────────────────────────

@app.route("/api/health", methods=["GET"])
def health():
    logger.info("[REST] GET /api/health")
    return jsonify({"status": "ok", "sessions": len(active_sessions)})


@app.route("/api/jobs", methods=["GET"])
def list_jobs():
    logger.info("[REST] GET /api/jobs")
    return jsonify(get_all_jobs())


@app.route("/api/jobs/<job_id>", methods=["GET"])
def get_job_detail(job_id):
    logger.info(f"[REST] GET /api/jobs/{job_id}")
    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(job)


@app.route("/api/jobs", methods=["POST"])
def upload_job():
    """Company uploads a new job description."""
    data = request.json or {}
    logger.info(f"[REST] POST /api/jobs | title={data.get('title')} company={data.get('company')}")
    try:
        job = add_job(data)
        return jsonify(job), 201
    except ValueError as e:
        logger.warning(f"[REST] Job upload validation failed: {e}")
        return jsonify({"error": str(e)}), 400


@app.route("/api/interview/start", methods=["POST"])
def start_interview():
    data = request.json or {}
    session_id = str(uuid.uuid4())

    log = StepLogger(session_id)
    log.step(
        "REST: start_interview",
        candidate=data.get("candidateName"),
        job_id=data.get("jobId"),
    )

    job_id = data.get("jobId")
    job = get_job(job_id)
    if not job:
        log.error(f"Job not found: {job_id}")
        return jsonify({"error": f"Job not found: {job_id}"}), 404

    orchestrator = InterviewOrchestrator(
        candidate_name=data.get("candidateName", "Candidate"),
        job=job,
        session_id=session_id,
    )
    orchestrators[session_id] = orchestrator
    active_sessions[session_id] = {
        "candidateName": data.get("candidateName"),
        "jobId": job_id,
        "jobTitle": job["title"],
        "company": job["company"],
        "status": "waiting",
        "startTime": datetime.utcnow().isoformat(),
        "questionsAnswered": 0,
        "currentElo": 1200,
        "currentPhase": "warmup",
        "reqs_met": 0,
        "deal_breakers": [],
    }
    log.step("Session created", session_id=session_id)
    return jsonify({"sessionId": session_id, "status": "created", "job": {
        "title": job["title"],
        "company": job["company"],
        "seniority": job.get("seniority"),
    }})


@app.route("/api/interview/<session_id>/scorecard", methods=["GET"])
def get_scorecard(session_id):
    logger.info(f"[REST] GET /api/interview/{session_id}/scorecard")
    if session_id not in orchestrators:
        return jsonify({"error": "Session not found"}), 404
    scorecard = orchestrators[session_id].get_scorecard()
    return jsonify(scorecard)


@app.route("/api/sessions", methods=["GET"])
def list_sessions():
    logger.info("[REST] GET /api/sessions")
    return jsonify(list(active_sessions.items()))


@app.route("/api/sessions/<session_id>", methods=["GET"])
def get_session(session_id):
    if session_id not in active_sessions:
        return jsonify({"error": "Not found"}), 404
    meta = active_sessions[session_id]
    if session_id in orchestrators:
        o = orchestrators[session_id]
        meta["knowledgeMap"] = o.state.get("knowledge_map", {})
    return jsonify(meta)


# ── WebSocket ─────────────────────────────────────────────────────────────────

@socketio.on("connect")
def on_connect():
    logger.info(f"[WS] Client connected: {request.sid}")


@socketio.on("disconnect")
def on_disconnect():
    logger.info(f"[WS] Client disconnected: {request.sid}")


@socketio.on("join_interview")
def on_join(data):
    session_id = data.get("sessionId")
    logger.info(f"[WS] join_interview | session={session_id[:8] if session_id else 'None'}")

    if not session_id or session_id not in orchestrators:
        emit("error", {"message": "Invalid session ID"})
        logger.warning(f"[WS] join_interview: session not found {session_id}")
        return

    join_room(session_id)
    active_sessions[session_id]["status"] = "active"

    log = StepLogger(session_id)
    log.step("WS: join_interview — starting interview")
    orchestrator = orchestrators[session_id]
    opening = orchestrator.start()
    log.step("Opening message generated")

    emit("interview_message", {
        "type": "ai",
        "message": opening["message"],
        "phase": opening["phase"],
        "difficulty": opening["difficulty"],
        "elo": opening["elo"],
        "questionsAsked": 0,
        "jobTitle": active_sessions[session_id]["jobTitle"],
        "company": active_sessions[session_id]["company"],
    })


@socketio.on("candidate_answer")
def on_answer(data):
    session_id = data.get("sessionId")
    answer = (data.get("answer") or "").strip()
    answer_type = data.get("type", "text")

    logger.info(f"[WS] candidate_answer | session={session_id[:8] if session_id else 'None'} | type={answer_type} | len={len(answer)}")

    if not session_id or session_id not in orchestrators:
        emit("error", {"message": "Session not found"})
        return

    if not answer:
        emit("error", {"message": "Answer cannot be empty"})
        return

    emit("ai_thinking", {"thinking": True}, room=session_id)

    log = StepLogger(session_id)
    log.step("WS: candidate_answer received")
    orchestrator = orchestrators[session_id]

    try:
        result = orchestrator.process_answer(answer, answer_type)
        log.step("process_answer completed", phase=result["phase"], is_complete=result.get("is_complete"))
    except Exception as e:
        log.error("process_answer raised an exception", exc=e)
        emit("error", {"message": "Internal error processing answer. Check server logs."}, room=session_id)
        return

    active_sessions[session_id]["questionsAnswered"] = orchestrator.state["questions_asked"]
    active_sessions[session_id]["currentElo"] = round(orchestrator.state["elo_rating"])
    active_sessions[session_id]["currentPhase"] = result["phase"]
    active_sessions[session_id]["reqs_met"] = result.get("jd_requirements_met", 0)
    active_sessions[session_id]["deal_breakers"] = result.get("deal_breaker_flags", [])

    emit("interview_update", {
        "type": "ai",
        "message": result["message"],
        "phase": result["phase"],
        "difficulty": result["difficulty"],
        "elo": result["elo"],
        "score": result.get("score"),
        "knowledgeMap": result.get("knowledge_map", {}),
        "questionsAsked": orchestrator.state["questions_asked"],
        "isComplete": result.get("is_complete", False),
        "reqsMet": result.get("jd_requirements_met", 0),
        "dealBreakerFlags": result.get("deal_breaker_flags", []),
        "thinking": False,
    }, room=session_id)

    if result.get("is_complete"):
        log.step("Interview complete — generating final scorecard")
        try:
            scorecard = orchestrator.get_scorecard()
            active_sessions[session_id]["status"] = "completed"
            emit("interview_complete", {"scorecard": scorecard}, room=session_id)
            log.complete("Scorecard emitted to client")
        except Exception as e:
            log.error("Scorecard generation failed", exc=e)
            emit("error", {"message": "Failed to generate scorecard. Check server logs."}, room=session_id)


@socketio.on("request_scorecard")
def on_request_scorecard(data):
    session_id = data.get("sessionId")
    logger.info(f"[WS] request_scorecard | session={session_id[:8] if session_id else 'None'}")
    if session_id in orchestrators:
        scorecard = orchestrators[session_id].get_scorecard()
        emit("scorecard_ready", {"scorecard": scorecard})


@socketio.on("recruiter_join")
def on_recruiter_join(data):
    session_id = data.get("sessionId")
    if session_id:
        join_room(f"recruiter_{session_id}")
        logger.info(f"[WS] Recruiter joined session: {session_id[:8]}")
        if session_id in active_sessions:
            emit("session_snapshot", active_sessions[session_id])


if __name__ == "__main__":
    logger.info("🚀 NexusInterview backend starting on http://localhost:5000")
    logger.info("📋 Logs: nexus_interview.log")
    socketio.run(app, debug=False, port=5000, host="0.0.0.0")
