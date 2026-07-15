from tech_radar.infrastructure.security.rate_limiter import InMemoryRateLimiter


def test_allows_up_to_the_configured_limit() -> None:
    limiter = InMemoryRateLimiter(max_requests=3, window_seconds=60)

    results = [limiter.allow("1.2.3.4") for _ in range(3)]

    assert results == [True, True, True]


def test_rejects_once_limit_exceeded_within_window() -> None:
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)

    limiter.allow("1.2.3.4")
    limiter.allow("1.2.3.4")

    assert limiter.allow("1.2.3.4") is False


def test_tracks_keys_independently() -> None:
    limiter = InMemoryRateLimiter(max_requests=1, window_seconds=60)

    assert limiter.allow("1.2.3.4") is True
    assert limiter.allow("5.6.7.8") is True
    assert limiter.allow("1.2.3.4") is False


def test_zero_limit_disables_limiting() -> None:
    limiter = InMemoryRateLimiter(max_requests=0, window_seconds=60)

    assert all(limiter.allow("1.2.3.4") for _ in range(10))
