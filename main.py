"""
Telegram Remote PC Controller - Ana giriş noktası.

Kullanım:
    python main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Proje kökünü Python path'e ekle
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.core.logger import logger
from src.handlers.bot import RemotePCBot


def main() -> None:
    """Agent'ı başlat."""
    logger.info("=" * 50)
    logger.info("Telegram Remote PC Controller v1.0.0")
    logger.info("=" * 50)

    try:
        bot = RemotePCBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Kullanıcı tarafından durduruldu.")
    except Exception as exc:
        logger.critical("Kritik hata: %s", exc, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
