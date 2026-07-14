"""
Driver alertness scoring system.
"""
import time
import config


class DriverScoreManager:
    def __init__(self):
        self.score = config.SCORE_START
        self._last_recovery_tick = time.time()

    def penalize(self, amount):
        self.score = max(config.SCORE_MIN, self.score - amount)
        return self.score

    def penalize_eye(self):
        return self.penalize(config.SCORE_PENALTY_EYE)

    def penalize_yawn(self):
        return self.penalize(config.SCORE_PENALTY_YAWN)

    def penalize_head(self):
        return self.penalize(config.SCORE_PENALTY_HEAD)

    def tick_recovery(self):
        """Call once per frame; slowly recovers score during alert driving."""
        now = time.time()
        if now - self._last_recovery_tick >= config.SCORE_RECOVERY_INTERVAL_SECONDS:
            self.score = min(config.SCORE_MAX, self.score + config.SCORE_RECOVERY_PER_TICK)
            self._last_recovery_tick = now
        return self.score

    def risk_level(self):
        for level, (low, high) in config.RISK_LEVELS.items():
            if low <= self.score <= high:
                return level
        return "UNKNOWN"

    def reset(self):
        self.score = config.SCORE_START
        self._last_recovery_tick = time.time()
