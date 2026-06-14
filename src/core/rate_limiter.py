"""Rate limiting modülü."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Deque

from src.config import RATE_LIMIT_COMMANDS, RATE_LIMIT_WINDOW
from src.core.logger import logger


class RateLimiter:
    """Kullanıcı bazlı rate limiting."""

    def __init__(
        self,
        max_commands: int = RATE_LIMIT_COMMANDS,
        window_seconds: int = RATE_LIMIT_WINDOW,
    ) -> None:
        self.max_commands = max_commands
        self.window_seconds = window_seconds
        self._requests: dict[int, Deque[float]] = defaultdict(deque)

    def is_allowed(self, user_id: int) -> bool:
        """Kullanıcının komut gönderip gönderemeyeceğini kontrol et."""
        now = time.time()
        requests = self._requests[user_id]

        # Eski istekleri temizle
        while requests and requests[0] < now - self.window_seconds:
            requests.popleft()

        if len(requests) >= self.max_commands:
            logger.warning(
                "Rate limit aşıldı: user_id=%s, istek=%d/%d",
                user_id,
                len(requests),
                self.max_commands,
            )
            return False

        requests.append(now)
        return True

    def remaining(self, user_id: int) -> int:
        """Kalan izin verilen komut sayısı."""
        now = time.time()
        requests = self._requests[user_id]
        while requests and requests[0] < now - self.window_seconds:
            requests.popleft()
        return max(0, self.max_commands - len(requests))


# Global rate limiter instance
rate_limiter = RateLimiter()
