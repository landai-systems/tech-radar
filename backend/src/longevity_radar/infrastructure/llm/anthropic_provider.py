from __future__ import annotations

import structlog
from anthropic import AsyncAnthropic
from anthropic.types import TextBlockParam
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from longevity_radar.application.ports.llm import LLMResponse, ModelTier, StructuredLLMResponse
from longevity_radar.infrastructure.llm.pricing import estimate_cost_usd

_STRUCTURED_OUTPUT_TOOL_NAME = "emit_result"

logger = structlog.get_logger(__name__)

# TODO: Anthropic's Batch API would cut cost further, but daily volume here
# is a few dozen papers at most -- the added async-polling complexity isn't
# worth it until per-run item counts are much higher. Swap point: this
# class's `complete()` method.


class AnthropicLLMProvider:
    def __init__(self, api_key: str, model_cheap: str, model_capable: str) -> None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._models = {ModelTier.CHEAP: model_cheap, ModelTier.CAPABLE: model_capable}

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def complete(
        self,
        *,
        system: str,
        prompt: str,
        tier: ModelTier,
        max_tokens: int = 1024,
        cache_system_prompt: bool = False,
    ) -> LLMResponse:
        model = self._models[tier]
        system_param: str | list[TextBlockParam] = (
            [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
            if cache_system_prompt
            else system
        )

        response = await self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_param,
            messages=[{"role": "user", "content": prompt}],
            # Every caller of this provider wants a short label or a strict
            # JSON payload, never visible chain-of-thought. Observed in
            # production: with thinking left to its (adaptive) default, a
            # 50-paper synthesis prompt burned the entire max_tokens budget
            # on reasoning before emitting any answer text, both empty and
            # truncated-mid-JSON failures traced back to this.
            thinking={"type": "disabled"},
        )

        text = "".join(block.text for block in response.content if block.type == "text")
        if not text and response.usage.output_tokens > 0:
            # Output tokens were spent (billable) but no text block came back
            # -- e.g. max_tokens was hit before any text block was emitted.
            # Surfacing stop_reason here is the only way to diagnose that
            # from the caller's side, which otherwise just sees an empty string.
            logger.warning(
                "anthropic_empty_text_despite_output_tokens",
                model=model,
                stop_reason=response.stop_reason,
                output_tokens=response.usage.output_tokens,
            )
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        # Simplified: prompt-cache reads are billed at a discount by
        # Anthropic but counted here at full input price -- a conservative
        # (over-)estimate, which is the safe direction for a budget guard.
        cost_usd = estimate_cost_usd(model, input_tokens, output_tokens)

        return LLMResponse(text=text, input_tokens=input_tokens, output_tokens=output_tokens, cost_usd=cost_usd)

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
    )
    async def complete_structured(
        self,
        *,
        system: str,
        prompt: str,
        tier: ModelTier,
        schema: dict,
        max_tokens: int = 1024,
        cache_system_prompt: bool = False,
    ) -> StructuredLLMResponse:
        model = self._models[tier]
        system_param: str | list[TextBlockParam] = (
            [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
            if cache_system_prompt
            else system
        )

        response = await self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_param,
            messages=[{"role": "user", "content": prompt}],
            tools=[
                {
                    "name": _STRUCTURED_OUTPUT_TOOL_NAME,
                    "description": "Emit the structured result for this request.",
                    "input_schema": schema,
                }
            ],
            tool_choice={"type": "tool", "name": _STRUCTURED_OUTPUT_TOOL_NAME},
            thinking={"type": "disabled"},
        )

        tool_use_block = next((b for b in response.content if b.type == "tool_use"), None)
        data = tool_use_block.input if tool_use_block is not None else None
        if data is None:
            logger.warning(
                "anthropic_structured_call_missing_tool_use",
                model=model,
                stop_reason=response.stop_reason,
            )

        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        cost_usd = estimate_cost_usd(model, input_tokens, output_tokens)

        return StructuredLLMResponse(
            data=data, input_tokens=input_tokens, output_tokens=output_tokens, cost_usd=cost_usd
        )
