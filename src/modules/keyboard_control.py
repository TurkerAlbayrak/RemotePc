"""Klavye kontrol modülü."""

from __future__ import annotations

import pyautogui

from src.core.logger import logger

pyautogui.PAUSE = 0.05


def type_text(text: str) -> str:
    """Verilen metni yaz."""
    logger.info("Metin yazılıyor: %s...", text[:50])
    pyautogui.typewrite(text, interval=0.02) if text.isascii() else _type_unicode(text)
    return f"⌨️ Metin yazıldı: `{text[:100]}{'...' if len(text) > 100 else ''}`"


def _type_unicode(text: str) -> None:
    """Unicode karakterleri pyperclip ile yapıştır."""
    import pyperclip

    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")


# Desteklenen tuş eşlemeleri
KEY_MAP: dict[str, str] = {
    "ctrl": "ctrl",
    "control": "ctrl",
    "alt": "alt",
    "shift": "shift",
    "win": "win",
    "windows": "win",
    "tab": "tab",
    "enter": "enter",
    "esc": "esc",
    "escape": "esc",
    "delete": "delete",
    "backspace": "backspace",
    "space": "space",
    "up": "up",
    "down": "down",
    "left": "left",
    "right": "right",
    "home": "home",
    "end": "end",
    "pageup": "pageup",
    "pagedown": "pagedown",
    "f1": "f1", "f2": "f2", "f3": "f3", "f4": "f4",
    "f5": "f5", "f6": "f6", "f7": "f7", "f8": "f8",
    "f9": "f9", "f10": "f10", "f11": "f11", "f12": "f12",
}


def press_hotkey(*keys: str) -> str:
    """Tuş kombinasyonu gönder."""
    mapped = []
    for key in keys:
        normalized = key.lower().strip()
        mapped.append(KEY_MAP.get(normalized, normalized))

    logger.info("Hotkey: %s", "+".join(mapped))
    pyautogui.hotkey(*mapped)
    return f"⌨️ Hotkey gönderildi: `{' + '.join(mapped)}`"


def parse_hotkey(hotkey_str: str) -> list[str]:
    """Hotkey string'ini parse et. Örn: 'ctrl shift esc'"""
    return hotkey_str.strip().split()
