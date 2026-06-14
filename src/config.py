"""Uygulama yapılandırması."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Proje kök dizini
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get_int(key: str, default: int) -> int:
    """Ortam değişkenini int olarak oku."""
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


def _get_float(key: str, default: float) -> float:
    """Ortam değişkenini float olarak oku."""
    try:
        return float(os.getenv(key, str(default)))
    except ValueError:
        return default


# Telegram
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
OWNER_ID: int = _get_int("OWNER_ID", 0)

# Logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: str = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "agent.log"))

# Rate limiting
RATE_LIMIT_COMMANDS: int = _get_int("RATE_LIMIT_COMMANDS", 10)
RATE_LIMIT_WINDOW: int = _get_int("RATE_LIMIT_WINDOW", 60)

# Canlı akış
LIVE_SCREEN_INTERVAL: float = _get_float("LIVE_SCREEN_INTERVAL", 2.0)
WEBCAM_LIVE_INTERVAL: float = _get_float("WEBCAM_LIVE_INTERVAL", 3.0)

# Dosya limitleri
MAX_FILE_SIZE_MB: int = _get_int("MAX_FILE_SIZE_MB", 50)
MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024

# Sistem izleme
MONITOR_INTERVAL: int = _get_int("MONITOR_INTERVAL", 60)
CPU_ALERT_THRESHOLD: float = _get_float("CPU_ALERT_THRESHOLD", 90.0)
DISK_ALERT_THRESHOLD: float = _get_float("DISK_ALERT_THRESHOLD", 90.0)

# Klasör yolları
USER_HOME = Path.home()
DESKTOP_DIR = USER_HOME / "Desktop"
DOWNLOADS_DIR = USER_HOME / "Downloads"
DOCUMENTS_DIR = USER_HOME / "Documents"

FOLDER_MAP: dict[str, Path] = {
    "desktop": DESKTOP_DIR,
    "downloads": DOWNLOADS_DIR,
    "documents": DOCUMENTS_DIR,
}

# Uygulama yapılandırması
APPS_CONFIG_PATH = BASE_DIR / "config" / "apps.json"


def load_apps_config() -> dict[str, Any]:
    """Uygulama yollarını JSON dosyasından yükle."""
    if not APPS_CONFIG_PATH.exists():
        return {}
    with open(APPS_CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def validate_config() -> list[str]:
    """Yapılandırma doğrulama - eksik değerleri döndür."""
    errors: list[str] = []
    if not BOT_TOKEN:
        errors.append("BOT_TOKEN tanımlı değil (.env dosyasını kontrol edin)")
    if OWNER_ID == 0:
        errors.append("OWNER_ID tanımlı değil (.env dosyasını kontrol edin)")
    return errors
