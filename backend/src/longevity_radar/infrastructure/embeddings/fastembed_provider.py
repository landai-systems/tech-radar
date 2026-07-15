from __future__ import annotations

import asyncio

from fastembed import TextEmbedding

from longevity_radar.infrastructure.persistence.models import EMBEDDING_DIM


class FastEmbedProvider:
    """CPU-only ONNX embeddings via fastembed -- no torch/GPU dependency, no
    external API key. `embed()` runs the (synchronous, CPU-bound) model call
    in a worker thread so it doesn't block the event loop."""

    def __init__(self, model_name: str) -> None:
        self._model = TextEmbedding(model_name=model_name)

    @property
    def dimension(self) -> int:
        return EMBEDDING_DIM

    async def embed(self, texts: list[str]) -> list[list[float]]:
        def _run() -> list[list[float]]:
            return [vector.tolist() for vector in self._model.embed(texts)]

        return await asyncio.to_thread(_run)
