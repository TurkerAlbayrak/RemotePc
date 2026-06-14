"""Ekran görüntüsü modülü."""

from __future__ import annotations

import io

import mss
import pyautogui
from PIL import Image, ImageDraw

from src.core.logger import logger


def _capture_all_monitors(show_cursor: bool = False) -> Image.Image:
    """Tüm monitörlerin ekran görüntüsünü al."""
    with mss.mss() as sct:
        # Tüm monitörleri birleştir
        monitor = sct.monitors[0]  # 0 = tüm monitörler
        screenshot = sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")

    if show_cursor:
        try:
            x, y = pyautogui.position()
            draw = ImageDraw.Draw(img)
            # İmleç çizimi
            size = 10
            draw.line([(x, y - size), (x, y + size)], fill="red", width=2)
            draw.line([(x - size, y), (x + size, y)], fill="red", width=2)
        except Exception as exc:
            logger.warning("İmleç çizilemedi: %s", exc)

    return img


def take_screenshot(
    show_cursor: bool = False,
    monitor_index: int | None = None,
) -> bytes:
    """PNG formatında ekran görüntüsü al."""
    logger.info("Ekran görüntüsü alınıyor (cursor=%s)", show_cursor)

    if monitor_index is not None:
        with mss.mss() as sct:
            if monitor_index >= len(sct.monitors):
                raise ValueError(f"Monitör {monitor_index} bulunamadı")
            screenshot = sct.grab(sct.monitors[monitor_index])
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
    else:
        img = _capture_all_monitors(show_cursor)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    buffer.seek(0)
    return buffer.getvalue()


def take_screenshot_jpeg(quality: int = 60) -> bytes:
    """JPEG formatında sıkıştırılmış ekran görüntüsü al (canlı akış için)."""
    img = _capture_all_monitors(show_cursor=False)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    buffer.seek(0)
    return buffer.getvalue()


def get_monitor_count() -> int:
    """Bağlı monitör sayısını döndür."""
    with mss.mss() as sct:
        return len(sct.monitors) - 1  # 0 indeksi tüm monitörler
