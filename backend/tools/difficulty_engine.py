import math
from utils.logger import get_logger

logger = get_logger("nexus.difficulty")

INITIAL_ELO = 1200
ELO_K = 32
MIN_ELO = 800
MAX_ELO = 2400


class DifficultyEngine:
    """Elo-based adaptive difficulty. Each answer is a match vs the question's difficulty."""

    def update_elo(self, current_elo: float, score: float) -> float:
        if score >= 7.5:
            outcome = 1.0
        elif score >= 4.5:
            outcome = 0.5
        else:
            outcome = 0.0

        q_elo = current_elo + 50  # questions slightly above current level
        expected = 1 / (1 + math.pow(10, (q_elo - current_elo) / 400))
        new_elo = current_elo + ELO_K * (outcome - expected)
        new_elo = max(MIN_ELO, min(MAX_ELO, new_elo))

        logger.debug(
            f"[Elo] score={score} outcome={outcome} elo {current_elo:.0f}→{new_elo:.0f}"
        )
        return new_elo

    def get_difficulty(self, elo: float) -> float:
        return max(0.05, min(0.95, (elo - MIN_ELO) / (MAX_ELO - MIN_ELO)))

    def get_label(self, elo: float) -> str:
        if elo < 1000: return "entry-level"
        if elo < 1200: return "junior"
        if elo < 1500: return "mid-level"
        if elo < 1800: return "senior"
        return "staff/principal"
