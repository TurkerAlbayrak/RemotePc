"""Dosya gezgini modülü."""

from __future__ import annotations

import os
import subprocess

import psutil

from src.config import FOLDER_MAP
from src.core.logger import logger


def open_folder(folder_name: str) -> str:
    """Klasörü Windows Explorer'da aç."""
    folder_key = folder_name.lower().strip()
    folder_path = FOLDER_MAP.get(folder_key)

    if not folder_path:
        available = ", ".join(FOLDER_MAP.keys())
        return f"❌ Bilinmeyen klasör: `{folder_name}`\n\nMevcut: {available}"

    if not folder_path.exists():
        folder_path.mkdir(parents=True, exist_ok=True)

    logger.info("Klasör açılıyor: %s", folder_path)
    os.startfile(str(folder_path))
    return f"📂 `{folder_key.title()}` klasörü açıldı."


def list_explorer_windows() -> str:
    """Açık Explorer pencerelerini listele."""
    explorer_procs: list[str] = []

    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if proc.info["name"] and proc.info["name"].lower() == "explorer.exe":
                cmdline = proc.info.get("cmdline") or []
                if len(cmdline) > 1:
                    explorer_procs.append(f"PID {proc.info['pid']}: {' '.join(cmdline[1:])}")
                else:
                    explorer_procs.append(f"PID {proc.info['pid']}: Ana Explorer")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not explorer_procs:
        return "📂 Açık Explorer penceresi bulunamadı."

    lines = ["📂 **Açık Explorer Pencereleri**\n"]
    for entry in explorer_procs[:15]:
        lines.append(f"• {entry}")
    return "\n".join(lines)


def open_url(url: str) -> str:
    """URL'yi varsayılan tarayıcıda aç."""
    import webbrowser

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    logger.info("URL açılıyor: %s", url)
    webbrowser.open(url)
    return f"🌐 URL açıldı: `{url}`"
