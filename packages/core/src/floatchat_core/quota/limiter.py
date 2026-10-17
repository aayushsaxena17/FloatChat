"""A sliding-window rate limiter (ADR-0088).

``RedisWindowStore`` keeps one sorted set per key (members are request timestamps) and decides
in a single Lua script; ``MemoryWindowStore`` is the same algorithm in the process and serves
both the tests and the fallback when Redis is unreachable. The limiter is a cost control, not
an authorisation control: an unreachable Redis degrades to the per-process window and counts
the fallback instead of taking the API down.
"""

import logging
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

log = logging.getLogger("floatchat.quota")

LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]
redis.call('ZREMRANGEBYSCORE', key, 0, now - window)
local count = redis.call('ZCARD', key)
if count < limit then
  redis.call('ZADD', key, now, member)
  redis.call('PEXPIRE', key, math.ceil(window * 1000))
  return {1, limit - count - 1, 0}
end
local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
local retry = window - (now - tonumber(oldest[2]))
return {0, 0, math.ceil(retry)}
"""


@dataclass(frozen=True)
class Verdict:
    allowed: bool
    limit: int
    remaining: int
    retry_after: int
    fallback: bool = False


class WindowStore(Protocol):
    def hit(self, key: str, limit: int, window: float, now: float) -> tuple[bool, int, int]: ...


class MemoryWindowStore:
    def __init__(self, max_keys: int = 50_000) -> None:
        self._windows: dict[str, deque[float]] = {}
        self._lock = threading.Lock()
        self._max_keys = max_keys

    def hit(self, key: str, limit: int, window: float, now: float) -> tuple[bool, int, int]:
        with self._lock:
            if key not in self._windows and len(self._windows) >= self._max_keys:
                self._windows.clear()
            stamps = self._windows.setdefault(key, deque())
            while stamps and stamps[0] <= now - window:
                stamps.popleft()
            if len(stamps) < limit:
                stamps.append(now)
                return True, limit - len(stamps), 0
            retry = window - (now - stamps[0])
            return False, 0, max(1, int(-(-retry // 1)))


class RedisWindowStore:
    def __init__(self, client: Any) -> None:
        self.client = client
        self._script = client.register_script(LUA)

    def hit(self, key: str, limit: int, window: float, now: float) -> tuple[bool, int, int]:
        allowed, remaining, retry = self._script(
            keys=[key], args=[now, window, limit, f"{now:.6f}:{threading.get_ident()}"]
        )
        return bool(allowed), int(remaining), int(retry)


class RateLimiter:
    def __init__(
        self,
        store: WindowStore | None = None,
        *,
        fallback: WindowStore | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.store = store
        self.fallback = fallback or MemoryWindowStore()
        self.clock = clock
        self.fallbacks = 0

    def check(self, key: str, limit: int, window: float) -> Verdict:
        now = self.clock()
        if self.store is not None:
            try:
                allowed, remaining, retry = self.store.hit(key, limit, window, now)
                return Verdict(allowed, limit, max(0, remaining), retry)
            except Exception as error:
                self.fallbacks += 1
                if self.fallbacks in (1, 10, 100, 1000):
                    log.warning(
                        "rate limiter store failed (%s); using the process window",
                        type(error).__name__,
                    )
        allowed, remaining, retry = self.fallback.hit(key, limit, window, now)
        return Verdict(allowed, limit, max(0, remaining), retry, fallback=self.store is not None)
