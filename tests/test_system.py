"""Sistem modülü testleri."""

from __future__ import annotations

import os

os.environ["BOT_TOKEN"] = "test_token"
os.environ["OWNER_ID"] = "12345"


class TestHelpers:
    """Yardımcı fonksiyon testleri."""

    def test_format_bytes(self) -> None:
        from src.utils.helpers import format_bytes

        assert "KB" in format_bytes(1024)
        assert "MB" in format_bytes(1024 * 1024)
        assert "GB" in format_bytes(1024 * 1024 * 1024)

    def test_format_uptime(self) -> None:
        from src.utils.helpers import format_uptime

        result = format_uptime(3661)
        assert "1 saat" in result
        assert "1 dk" in result

    def test_format_uptime_days(self) -> None:
        from src.utils.helpers import format_uptime

        result = format_uptime(90000)
        assert "1 gün" in result

    def test_get_system_info_keys(self) -> None:
        from src.utils.helpers import get_system_info

        info = get_system_info()
        expected_keys = {
            "cpu_percent", "ram_percent", "disk_percent",
            "hostname", "local_ip", "uptime",
        }
        assert expected_keys.issubset(info.keys())

    def test_format_system_status(self) -> None:
        from src.utils.helpers import format_system_status, get_system_info

        info = get_system_info()
        status = format_system_status(info)
        assert "Sistem Durumu" in status
        assert "CPU" in status


class TestKeyboardControl:
    """Klavye kontrol testleri."""

    def test_parse_hotkey(self) -> None:
        from src.modules.keyboard_control import parse_hotkey

        keys = parse_hotkey("ctrl shift esc")
        assert keys == ["ctrl", "shift", "esc"]

    def test_key_map_exists(self) -> None:
        from src.modules.keyboard_control import KEY_MAP

        assert "ctrl" in KEY_MAP
        assert "alt" in KEY_MAP
        assert "win" in KEY_MAP


class TestConfig:
    """Yapılandırma testleri."""

    def test_validate_config_missing_token(self) -> None:
        from src.config import validate_config

        with __import__("unittest.mock", fromlist=["patch"]).patch("src.config.BOT_TOKEN", ""):
            errors = validate_config()
            assert any("BOT_TOKEN" in e for e in errors)

    def test_folder_map(self) -> None:
        from src.config import FOLDER_MAP

        assert "desktop" in FOLDER_MAP
        assert "downloads" in FOLDER_MAP
        assert "documents" in FOLDER_MAP
