from __future__ import annotations

from longevity_radar.domain.entities import Paper, TopicProfile


def keyword_match(paper: Paper, profile: TopicProfile) -> list[str]:
    """Cheap, deterministic first pass: substring match of topic keywords
    against title+abstract. Returns matched keywords (empty = no match)."""
    haystack = f"{paper.title} {paper.abstract}".lower()
    return [kw for kw in profile.keywords if kw.lower() in haystack]


def is_borderline(matched_keywords: list[str], *, borderline_threshold: int = 1) -> bool:
    """A single weak keyword hit is ambiguous enough to warrant an LLM
    judgment call; zero hits is filtered out immediately, multiple hits
    are accepted immediately -- only the single-match case is 'borderline'."""
    return len(matched_keywords) == borderline_threshold
