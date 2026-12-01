import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque

from fastapi import HTTPException, status


class SlidingWindowLimiter:
    def __init__(self):
        self._hits: dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()
        self._max_keys = 10000

    def check(self, key: str, limit: int, window_seconds: int):
        now = time.time()
        with self._lock:
            q = self._hits[key]
            while q and now - q[0] > window_seconds:
                q.popleft()

            if len(q) >= limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again later.",
                )
            q.append(now)

            # Remove expired keys to prevent unbounded memory growth from
            # repeated client IPs or other attacker-controlled key variations.
            expired = [
                stored_key
                for stored_key, hits in self._hits.items()
                if not hits or now - hits[-1] > window_seconds
            ]
            for stored_key in expired:
                self._hits.pop(stored_key, None)

            # Fail closed if this single-process limiter is flooded with keys.
            if len(self._hits) > self._max_keys:
                self._hits.pop(key, None)
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Rate limiter capacity reached. Please retry later.",
                )


limiter = SlidingWindowLimiter()
