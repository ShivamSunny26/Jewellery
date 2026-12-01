import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque

from fastapi import HTTPException, status


class SlidingWindowLimiter:
    def __init__(self):
        self._hits: dict[str, Deque[float]] = defaultdict(deque)
        self._windows: dict[str, int] = {}
        self._lock = Lock()
        self._max_keys = 10000

    def check(self, key: str, limit: int, window_seconds: int):
        now = time.time()
        with self._lock:
            q = self._hits.get(key)
            if q is None:
                # Expire entries using each key's own configured window.
                expired = [
                    stored_key
                    for stored_key, hits in self._hits.items()
                    if not hits or now - hits[-1] > self._windows.get(stored_key, 0)
                ]
                for stored_key in expired:
                    self._hits.pop(stored_key, None)
                    self._windows.pop(stored_key, None)

                if len(self._hits) >= self._max_keys:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Rate limiter capacity reached. Please retry later.",
                    )
                q = self._hits[key]
                self._windows[key] = window_seconds
            else:
                q = self._hits[key]
                self._windows[key] = max(self._windows.get(key, window_seconds), window_seconds)

            effective_window = self._windows[key]
            while q and now - q[0] > effective_window:
                q.popleft()

            if len(q) >= limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again later.",
                )
            q.append(now)


limiter = SlidingWindowLimiter()
