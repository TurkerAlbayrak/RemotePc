"""Pano (clipboard) yönetimi modülü."""

from __future__ import annotations

import pyperclip

from src.core.logger import logger


def get_clipboard() -> str:
    """Panodaki metni al."""
    try:
        text = pyperclip.paste()
        if not text:
            return "📋 Pano boş."
        preview = text[:500] + ("..." if len(text) > 500 else "")
        return f"📋 **Pano İçeriği:**\n\n```\n{preview}\n```"
    except Exception as exc:
        logger.error("Pano okunamadı: %s", exc)
        return f"❌ Pano okunamadı: {exc}"


def set_clipboard(text: str) -> str:
    """Panoyu güncelle."""
    try:
        pyperclip.copy(text)
        logger.info("Pano güncellendi: %s...", text[:50])
        return f"✅ Pano güncellendi."
    except Exception as exc:
        logger.error("Pano güncellenemedi: %s", exc)
        return f"❌ Pano güncellenemedi: {exc}"
