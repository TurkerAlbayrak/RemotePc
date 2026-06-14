"""Güç yönetimi modülü."""

from __future__ import annotations

import ctypes
import subprocess

from src.core.logger import logger


def shutdown_system() -> str:
    """Bilgisayarı kapat."""
    logger.info("Sistem kapatılıyor...")
    subprocess.run(["shutdown", "/s", "/t", "5"], check=False)
    return "🔴 Bilgisayar 5 saniye içinde kapatılacak."


def restart_system() -> str:
    """Bilgisayarı yeniden başlat."""
    logger.info("Sistem yeniden başlatılıyor...")
    subprocess.run(["shutdown", "/r", "/t", "5"], check=False)
    return "🔄 Bilgisayar 5 saniye içinde yeniden başlatılacak."


def sleep_system() -> str:
    """Bilgisayarı uyku moduna al."""
    logger.info("Sistem uyku moduna alınıyor...")
    subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=False)
    return "😴 Bilgisayar uyku moduna alınıyor."


def lock_system() -> str:
    """Ekranı kilitle."""
    logger.info("Ekran kilitleniyor...")
    ctypes.windll.user32.LockWorkStation()
    return "🔒 Ekran kilitlendi."
