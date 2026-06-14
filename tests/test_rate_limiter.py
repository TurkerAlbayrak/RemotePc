"""Rate limiter testleri."""

from __future__ import annotations

import os
import time

os.environ["BOT_TOKEN"] = "test_token"
os.environ["OWNER_ID"] = "12345"


class TestRateLimiter:
    """Rate limiter testleri."""

    def test_allows_within_limit(self) -> None:
        from src.core.rate_limiter import RateLimiter

        limiter = RateLimiter(max_commands=5, window_seconds=60)
        for _ in range(5):
            assert limiter.is_allowed(1) is True

    def test_blocks_over_limit(self) -> None:
        from src.core.rate_limiter import RateLimiter

        limiter = RateLimiter(max_commands=3, window_seconds=60)
        for _ in range(3):
            limiter.is_allowed(1)
        assert limiter.is_allowed(1) is False

    def test_remaining_count(self) -> None:
        from src.core.rate_limiter import RateLimiter

        limiter = RateLimiter(max_commands=5, window_seconds=60)
        limiter.is_allowed(1)
        limiter.is_allowed(1)
        assert limiter.remaining(1) == 3

    def test_window_expiry(self) -> None:
        from src.core.rate_limiter import RateLimiter

        limiter = RateLimiter(max_commands=2, window_seconds=1)
        limiter.is_allowed(1)
        limiter.is_allowed(1)
        assert limiter.is_allowed(1) is False

        time.sleep(1.1)
        assert limiter.is_allowed(1) is True

    def test_different_users_independent(self) -> None:
        from src.core.rate_limiter import RateLimiter

        limiter = RateLimiter(max_commands=2, window_seconds=60)
        limiter.is_allowed(1)
        limiter.is_allowed(1)
        assert limiter.is_allowed(1) is False
        assert limiter.is_allowed(2) is True
