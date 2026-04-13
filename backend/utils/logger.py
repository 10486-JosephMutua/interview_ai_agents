"""
NexusInterview — Step-by-Step Logger
Every agent action, tool call, state transition, and error is logged here.
If something breaks, grep the session_id to trace the exact failure point.
"""

import logging
import sys
from datetime import datetime

# ── Formatter ─────────────────────────────────────────────────────────────────

class NexusFormatter(logging.Formatter):
    COLORS = {
        "DEBUG":    "\033[36m",   # cyan
        "INFO":     "\033[32m",   # green
        "WARNING":  "\033[33m",   # yellow
        "ERROR":    "\033[31m",   # red
        "CRITICAL": "\033[35m",   # magenta
    }
    RESET = "\033[0m"

    def format(self, record):
        color = self.COLORS.get(record.levelname, "")
        ts = datetime.utcnow().strftime("%H:%M:%S.%f")[:-3]
        level = f"{color}{record.levelname:<8}{self.RESET}"
        return f"[{ts}] {level} | {record.getMessage()}"


def get_logger(name: str = "nexus") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(NexusFormatter())

    # File handler — full trace for debugging
    fh = logging.FileHandler("nexus_interview.log", mode="a", encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "[%(asctime)s] %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    ))

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger


# ── Session-scoped step logger ─────────────────────────────────────────────────

class StepLogger:
    """
    Wraps a logger with session context and numbered steps.
    Usage:
        log = StepLogger(session_id="abc123")
        log.step("Warmup node entered")
        log.tool("score_answer called", input={"score": 8})
        log.state("Phase transition", old="warmup", new="technical")
        log.error("LLM call failed", exc=e)
    """

    def __init__(self, session_id: str):
        self.session_id = session_id[:8]
        self._step = 0
        self._log = get_logger("nexus")

    def _prefix(self, tag: str) -> str:
        self._step += 1
        return f"[{self.session_id}] STEP {self._step:03d} [{tag}]"

    def step(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.info(f"{self._prefix('FLOW')} {msg}{extra}")

    def tool(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.info(f"{self._prefix('TOOL')} {msg}{extra}")

    def state(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.debug(f"{self._prefix('STATE')} {msg}{extra}")

    def llm(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.debug(f"{self._prefix('LLM')} {msg}{extra}")

    def score(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.info(f"{self._prefix('SCORE')} {msg}{extra}")

    def warn(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.warning(f"{self._prefix('WARN')} {msg}{extra}")

    def error(self, msg: str, exc: Exception = None, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        exc_msg = f"  EXCEPTION: {type(exc).__name__}: {exc}" if exc else ""
        self._log.error(f"{self._prefix('ERROR')} {msg}{extra}{exc_msg}")

    def complete(self, msg: str, **kwargs):
        extra = "  " + str(kwargs) if kwargs else ""
        self._log.info(f"{self._prefix('DONE')} {msg}{extra}")
