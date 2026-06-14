"""Uygulama yönetimi modülü."""

from __future__ import annotations

import glob
import os
import subprocess
from typing import Any

import psutil

from src.config import load_apps_config
from src.core.logger import logger


def _resolve_path(path_template: str) -> str | None:
    """Yol şablonundaki %USERNAME% gibi değişkenleri çöz."""
    resolved = path_template.replace("%USERNAME%", os.getenv("USERNAME", ""))

    # Wildcard desteği
    if "*" in resolved:
        matches = glob.glob(resolved)
        if matches:
            return matches[0]
        return None

    if os.path.exists(resolved) or resolved.endswith(".exe"):
        return resolved
    return None


def open_app(app_name: str) -> str:
    """Uygulamayı başlat."""
    apps = load_apps_config()
    app_key = app_name.lower().strip()

    if app_key not in apps:
        available = ", ".join(apps.keys())
        return f"❌ Bilinmeyen uygulama: `{app_name}`\n\nMevcut: {available}"

    app_config: dict[str, Any] = apps[app_key]
    paths: list[str] = app_config.get("paths", [])

    for path_template in paths:
        resolved = _resolve_path(path_template)
        if resolved:
            try:
                logger.info("Uygulama açılıyor: %s -> %s", app_key, resolved)
                if " --" in resolved:
                    parts = resolved.split(" --", 1)
                    subprocess.Popen(
                        [parts[0]] + parts[1].split(),
                        shell=False,
                    )
                else:
                    subprocess.Popen(resolved, shell=True)
                return f"✅ {app_config.get('name', app_key)} başlatıldı."
            except Exception as exc:
                logger.error("Uygulama açılamadı: %s", exc)
                continue

    return f"❌ {app_config.get('name', app_key)} bulunamadı veya açılamadı.\n`config/apps.json` dosyasını kontrol edin."


def close_app(app_name: str) -> str:
    """Uygulamayı kapat."""
    apps = load_apps_config()
    app_key = app_name.lower().strip()

    process_name = apps.get(app_key, {}).get("process_name", f"{app_key}.exe")
    killed = 0

    for proc in psutil.process_iter(["pid", "name"]):
        try:
            if proc.info["name"] and proc.info["name"].lower() == process_name.lower():
                proc.terminate()
                killed += 1
                logger.info("İşlem sonlandırıldı: PID=%s, name=%s", proc.info["pid"], process_name)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if killed:
        return f"✅ {process_name}: {killed} işlem sonlandırıldı."
    return f"⚠️ {process_name} çalışan işlem bulunamadı."


def list_available_apps() -> str:
    """Mevcut uygulamaları listele."""
    apps = load_apps_config()
    lines = ["📦 **Mevcut Uygulamalar**\n"]
    for key, config in apps.items():
        lines.append(f"• `{key}` - {config.get('name', key)}")
    return "\n".join(lines)
