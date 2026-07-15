from __future__ import annotations

import asyncio
import time


class AsyncRateLimiter:
    """Minimal single-process throttle: guarantees at least `min_interval`
    seconds between calls made through it. Good enough for a solo VPS
    hitting public APIs sequentially; not a distributed rate limiter."""

    def __init__(self, min_interval_seconds: float) -> None:
        self._min_interval = min_interval_seconds
        self._lock = asyncio.Lock()
        self._last_call: float | None = None

    async def wait(self) -> None:
        async with self._lock:
            now = time.monotonic()
            if self._last_call is not None:
                elapsed = now - self._last_call
                remaining = self._min_interval - elapsed
                if remaining > 0:
                    await asyncio.sleep(remaining)
            self._last_call = time.monotonic()
