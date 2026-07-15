from __future__ import annotations

from datetime import date, datetime, UTC

import structlog

from longevity_radar.application.budget import TokenCostBudget
from longevity_radar.application.ports.llm import LLMProvider, ModelTier
from longevity_radar.domain.entities import CriticalAppraisal, Digest, DigestTheme, Paper
from longevity_radar.domain.services.digest_formatter import render_digest_markdown
from longevity_radar.domain.value_objects import PaperId

logger = structlog.get_logger(__name__)

# Keeps each synthesis call's output comfortably inside max_tokens. Excluded
# papers are still ingested/indexed/appraised and remain queryable via RAG,
# they just don't get a themed narrative slot in this digest.
_MAX_PAPERS_PER_SYNTHESIS_CALL = 25

_SYNTHESIS_SYSTEM_PROMPT = """You are a synthesis editor for an aging/longevity research \
digest read by a senior bioinformatician. Group the given papers into 2-5 thematic clusters \
and call the tool with your breakdown. For each theme, write 2-4 sentences: what's new, \
what's likely hype vs. real signal (using the provided appraisal hints), and what would need \
to follow for this to matter. Never launder hype -- be explicit when a result is preliminary, \
underpowered, or animal-only despite human-relevance framing in the abstract. \
`paper_indices` refers to the 0-based index of papers in the order given below."""

_SYNTHESIS_SCHEMA = {
    "type": "object",
    "properties": {
        "themes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "summary": {"type": "string"},
                    "paper_indices": {"type": "array", "items": {"type": "integer"}},
                    "hype_flags": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["title", "summary", "paper_indices"],
            },
        },
    },
    "required": ["themes"],
}


class GenerateDigest:
    def __init__(self, llm: LLMProvider, budget: TokenCostBudget) -> None:
        self._llm = llm
        self._budget = budget

    async def run(
        self,
        digest_date: date,
        papers: list[Paper],
        appraisals: dict[PaperId, CriticalAppraisal],
    ) -> Digest:
        if not papers:
            return Digest(digest_date=digest_date, themes=[], markdown=render_digest_markdown(
                digest_date, [], {}, {}
            ), generated_at=datetime.now(UTC))

        synthesis_papers = papers[:_MAX_PAPERS_PER_SYNTHESIS_CALL]
        overflow_papers = papers[_MAX_PAPERS_PER_SYNTHESIS_CALL:]
        if overflow_papers:
            logger.warning(
                "digest_synthesis_input_truncated",
                included=len(synthesis_papers),
                excluded=len(overflow_papers),
            )

        prompt_lines = []
        for i, paper in enumerate(synthesis_papers):
            appraisal = appraisals.get(paper.id)
            hype = appraisal.hype_risk.value if appraisal else "unknown"
            design = appraisal.study_design.value if appraisal else "unknown"
            model_system = appraisal.model_system.value if appraisal else "unknown"
            prompt_lines.append(
                f"[{i}] {paper.title}\nAbstract: {paper.abstract}\n"
                f"Appraisal hints: design={design}, model_system={model_system}, hype_risk={hype}"
            )
        prompt = "\n\n".join(prompt_lines)

        response = await self._llm.complete_structured(
            system=_SYNTHESIS_SYSTEM_PROMPT,
            prompt=prompt,
            tier=ModelTier.CAPABLE,
            schema=_SYNTHESIS_SCHEMA,
            max_tokens=8192,
            cache_system_prompt=True,
        )
        self._budget.record(response.cost_usd)

        themes = self._parse_themes(response.data, synthesis_papers)
        if overflow_papers:
            themes.append(
                DigestTheme(
                    title="Additional papers (not summarized)",
                    summary=(
                        f"{len(overflow_papers)} further relevant papers were ingested today but "
                        "excluded from narrative synthesis due to volume; see the appraisal table."
                    ),
                    paper_ids=[p.id for p in overflow_papers],
                )
            )
        papers_by_id = {p.id: p for p in papers}
        markdown = render_digest_markdown(digest_date, themes, papers_by_id, appraisals)
        return Digest(digest_date=digest_date, themes=themes, markdown=markdown, generated_at=datetime.now(UTC))

    def _parse_themes(self, data: object, papers: list[Paper]) -> list[DigestTheme]:
        theme_items = data.get("themes", []) if isinstance(data, dict) else None
        if not theme_items:
            logger.warning("digest_synthesis_missing_tool_use")
            return [
                DigestTheme(
                    title="Today's papers",
                    summary="Synthesis unavailable (no structured response from the model); see table below.",
                    paper_ids=[p.id for p in papers],
                )
            ]

        themes: list[DigestTheme] = []
        for item in theme_items:
            indices = [i for i in item.get("paper_indices", []) if isinstance(i, int) and 0 <= i < len(papers)]
            themes.append(
                DigestTheme(
                    title=item.get("title", "Untitled theme"),
                    summary=item.get("summary", ""),
                    paper_ids=[papers[i].id for i in indices],
                    hype_flags=item.get("hype_flags", []),
                )
            )
        return themes
