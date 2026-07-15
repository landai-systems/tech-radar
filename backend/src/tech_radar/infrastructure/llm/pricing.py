from __future__ import annotations

# USD per million tokens (input, output). Verify against
# https://docs.anthropic.com/en/docs/about-claude/pricing before relying on
# this for real budgeting -- update here if Anthropic repricing occurs.
PRICING_PER_MILLION_TOKENS: dict[str, tuple[float, float]] = {
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-sonnet-5": (3.00, 15.00),
}

_DEFAULT_PRICING = (3.00, 15.00)


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    input_price, output_price = PRICING_PER_MILLION_TOKENS.get(model, _DEFAULT_PRICING)
    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000
