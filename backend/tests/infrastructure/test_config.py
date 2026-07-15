from tech_radar.domain.value_objects import TechDomain
from tech_radar.infrastructure.config import Settings


def test_topic_profile_builds_one_profile_per_domain() -> None:
    settings = Settings(
        topic_keywords_ai="transformer, llm",
        topic_keywords_nuclear_fusion="tokamak",
        topic_keywords_robotics="humanoid robot",
        topic_keywords_quantum_computing="qubit",
    )

    profile = settings.topic_profile()

    assert profile.keywords_for(TechDomain.AI) == ["transformer", "llm"]
    assert profile.keywords_for(TechDomain.NUCLEAR_FUSION) == ["tokamak"]
    assert profile.keywords_for(TechDomain.ROBOTICS) == ["humanoid robot"]
    assert profile.keywords_for(TechDomain.QUANTUM_COMPUTING) == ["qubit"]


def test_arxiv_category_list_merges_and_dedupes_across_domains() -> None:
    settings = Settings(
        arxiv_categories_ai="cs.AI,cs.LG",
        arxiv_categories_nuclear_fusion="physics.plasm-ph",
        arxiv_categories_robotics="cs.RO,cs.AI",
        arxiv_categories_quantum_computing="quant-ph",
    )

    categories = settings.arxiv_category_list()

    assert categories == ["cs.AI", "cs.LG", "physics.plasm-ph", "cs.RO", "quant-ph"]


def test_cors_origin_list_splits_and_strips() -> None:
    settings = Settings(cors_origins=" https://a.example , https://b.example ")

    assert settings.cors_origin_list() == ["https://a.example", "https://b.example"]
