"""Güvenlik modülü testleri."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

# Test ortamında OWNER_ID ayarla
os.environ["BOT_TOKEN"] = "test_token"
os.environ["OWNER_ID"] = "12345"


class TestSecurity:
    """Güvenlik testleri."""

    def test_is_owner_valid(self) -> None:
        from src.core.security import is_owner

        with patch("src.core.security.OWNER_ID", 12345):
            assert is_owner(12345) is True

    def test_is_owner_invalid(self) -> None:
        from src.core.security import is_owner

        with patch("src.core.security.OWNER_ID", 12345):
            assert is_owner(99999) is False

    def test_is_owner_none(self) -> None:
        from src.core.security import is_owner

        assert is_owner(None) is False

    def test_is_owner_zero(self) -> None:
        from src.core.security import is_owner

        with patch("src.core.security.OWNER_ID", 12345):
            assert is_owner(0) is False
