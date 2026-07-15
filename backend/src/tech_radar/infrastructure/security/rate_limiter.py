from __future__ import annotations

import time
from collections import defaultdict, deque


class InMemoryRateLimiter:
    """Fixed-window-free sliding-window limiter, keyed by an arbitrary
    string (typically client IP). Single-process, in-memory -- adequate for
    a solo-operator deployment behind one backend container; guards a
    public, LLM-cost-incurring endpoint (POST /query) against abuse without
    pulling in Redis or a third-party dependency for it."""

    def __init__(self, max_requests: int, window_seconds: float = 60.0) -> None:
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        if self._max_requests <= 0:
            return True
        now = time.monotonic()
        hits = self._hits[key]
        while hits and now - hits[0] > self._window_seconds:
            hits.popleft()
        if len(hits) >= self._max_requests:
            return False
        hits.append(now)
        return True
