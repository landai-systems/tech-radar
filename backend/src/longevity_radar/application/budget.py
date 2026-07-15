from __future__ import annotations

import structlog

logger = structlog.get_logger(__name__)


class BudgetExceededError(Exception):
    def __init__(self, spent_usd: float, limit_usd: float) -> None:
        super().__init__(f"Spent ${spent_usd:.4f} exceeds run budget of ${limit_usd:.4f}")
        self.spent_usd = spent_usd
        self.limit_usd = limit_usd


class TokenCostBudget:
    """Tracks cumulative LLM spend for a single pipeline run and raises once
    the configured cap is hit, so a runaway day's papers can't blow the
    monthly Anthropic bill on a solo project with no one else watching."""

    def __init__(self, limit_usd: float) -> None:
        self._limit_usd = limit_usd
        self._spent_usd = 0.0

    @property
    def spent_usd(self) -> float:
        return self._spent_usd

    def record(self, cost_usd: float) -> None:
        self._spent_usd += cost_usd
        logger.info("llm_spend", cost_usd=cost_usd, run_total_usd=self._spent_usd, limit_usd=self._limit_usd)
        if self._spent_usd > self._limit_usd:
            raise BudgetExceededError(self._spent_usd, self._limit_usd)
