from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Protocol


class ModelTier(StrEnum):
    CHEAP = "cheap"
    CAPABLE = "capable"


@dataclass(frozen=True, slots=True)
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    cost_usd: float


@dataclass(frozen=True, slots=True)
class StructuredLLMResponse:
    data: Any
    input_tokens: int
    output_tokens: int
    cost_usd: float


class LLMProvider(Protocol):
    async def complete(
        self,
        *,
        system: str,
        prompt: str,
        tier: ModelTier,
        max_tokens: int = 1024,
        cache_system_prompt: bool = False,
    ) -> LLMResponse:
        """`cache_system_prompt=True` marks the system prompt for Anthropic
        prompt caching -- worthwhile for the appraisal/synthesis system
        prompts that are reused across every paper/theme in a run."""
        ...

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
        """Forces the model to return data matching `schema` (a JSON Schema
        object) via tool-use, rather than asking it to emit JSON inside a
        text block. This is the only reliable way to get well-formed JSON
        back -- text-based JSON, even with explicit "no markdown fences"
        instructions, was observed in production to come back fenced,
        truncated, or with unescaped characters that broke `json.loads`."""
        ...
