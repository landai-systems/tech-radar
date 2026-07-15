import pytest

from longevity_radar.application.budget import BudgetExceededError, TokenCostBudget


def test_budget_accumulates_spend() -> None:
    budget = TokenCostBudget(limit_usd=1.0)
    budget.record(0.3)
    budget.record(0.3)
    assert budget.spent_usd == pytest.approx(0.6)


def test_budget_raises_when_exceeded() -> None:
    budget = TokenCostBudget(limit_usd=0.5)
    budget.record(0.3)
    with pytest.raises(BudgetExceededError):
        budget.record(0.3)
