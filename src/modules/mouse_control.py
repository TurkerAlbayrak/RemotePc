"""Fare kontrol modülü."""

from __future__ import annotations

import pyautogui

from src.core.logger import logger

# PyAutoGUI güvenlik ayarı
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05


def get_mouse_position() -> tuple[int, int]:
    """Mevcut fare konumunu al."""
    pos = pyautogui.position()
    return pos.x, pos.y


def move_mouse(x: int, y: int) -> str:
    """Fareyi belirtilen konuma taşı."""
    logger.info("Fare hareketi: (%d, %d)", x, y)
    pyautogui.moveTo(x, y, duration=0.2)
    return f"🖱 Fare ({x}, {y}) konumuna taşındı."


def click_mouse(button: str = "left") -> str:
    """Fare tıklaması."""
    logger.info("Fare tıklaması: %s", button)
    pyautogui.click(button=button)
    return f"🖱 {button} tıklama yapıldı."


def double_click() -> str:
    """Çift tıklama."""
    logger.info("Fare çift tıklama")
    pyautogui.doubleClick()
    return "🖱 Çift tıklama yapıldı."


def right_click() -> str:
    """Sağ tıklama."""
    logger.info("Fare sağ tıklama")
    pyautogui.rightClick()
    return "🖱 Sağ tıklama yapıldı."


def scroll_up(clicks: int = 3) -> str:
    """Yukarı kaydır."""
    logger.info("Fare yukarı kaydır: %d", clicks)
    pyautogui.scroll(clicks)
    return f"🖱 {clicks} birim yukarı kaydırıldı."


def scroll_down(clicks: int = 3) -> str:
    """Aşağı kaydır."""
    logger.info("Fare aşağı kaydır: %d", clicks)
    pyautogui.scroll(-clicks)
    return f"🖱 {clicks} birim aşağı kaydırıldı."


def get_position_message() -> str:
    """Fare konumu mesajı."""
    x, y = get_mouse_position()
    return f"🖱 Fare konumu: ({x}, {y})"
