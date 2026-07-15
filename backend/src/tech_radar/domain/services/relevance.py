from __future__ import annotations

from tech_radar.domain.entities import Paper, TopicProfile
from tech_radar.domain.value_objects import TechDomain


def keyword_match(paper: Paper, profile: TopicProfile) -> dict[TechDomain, list[str]]:
    """Cheap, deterministic first pass: substring match of each domain's
    keywords against title+abstract. Returns the matched keywords per
    domain (a paper can legitimately span more than one domain, e.g. an
    RL-for-robotics paper is both AI and Robotics); domains with zero hits
    are omitted from the result."""
    haystack = f"{paper.title} {paper.abstract}".lower()
    matches: dict[TechDomain, list[str]] = {}
    for domain_profile in profile.domain_profiles:
        hits = [kw for kw in domain_profile.keywords if kw.lower() in haystack]
        if hits:
            matches[domain_profile.domain] = hits
    return matches


def is_borderline(matches: dict[TechDomain, list[str]], *, borderline_threshold: int = 1) -> bool:
    """A single weak keyword hit (across all domains combined) is ambiguous
    enough to warrant an LLM judgment call; zero hits is filtered out
    immediately, multiple hits are accepted immediately -- only the
    single-match case is 'borderline'."""
    total_hits = sum(len(keywords) for keywords in matches.values())
    return total_hits == borderline_threshold
