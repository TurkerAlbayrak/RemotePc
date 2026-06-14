"""Yardımcı fonksiyonlar."""

from __future__ import annotations

import platform
import socket
from datetime import datetime, timedelta
from typing import Any

import psutil


def format_bytes(size: float) -> str:
    """Byte değerini okunabilir formata çevir."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


def format_uptime(seconds: float) -> str:
    """Uptime süresini okunabilir formata çevir."""
    delta = timedelta(seconds=int(seconds))
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    parts: list[str] = []
    if days:
        parts.append(f"{days} gün")
    if hours:
        parts.append(f"{hours} saat")
    if minutes:
        parts.append(f"{minutes} dk")
    parts.append(f"{secs} sn")
    return ", ".join(parts)


def get_local_ip() -> str:
    """Yerel IP adresini al."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "Alınamadı"


def get_system_info() -> dict[str, Any]:
    """Temel sistem bilgilerini topla."""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")

    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime_seconds = (datetime.now() - boot_time).total_seconds()

    return {
        "cpu_percent": cpu_percent,
        "ram_percent": memory.percent,
        "ram_used": format_bytes(memory.used),
        "ram_total": format_bytes(memory.total),
        "disk_percent": disk.percent,
        "disk_used": format_bytes(disk.used),
        "disk_total": format_bytes(disk.total),
        "os": platform.system(),
        "hostname": socket.gethostname(),
        "local_ip": get_local_ip(),
        "uptime": format_uptime(uptime_seconds),
        "uptime_seconds": uptime_seconds,
    }


def format_system_status(info: dict[str, Any]) -> str:
    """Sistem durumunu Telegram mesajı formatında döndür."""
    return (
        f"🖥 **Sistem Durumu**\n\n"
        f"💻 Bilgisayar: `{info['hostname']}`\n"
        f"🌐 IP: `{info['local_ip']}`\n"
        f"🖧 OS: `{platform.system()} {platform.release()}`\n"
        f"⏱ Uptime: `{info['uptime']}`\n\n"
        f"📊 **Kaynak Kullanımı**\n"
        f"🔲 CPU: `{info['cpu_percent']:.1f}%`\n"
        f"🧠 RAM: `{info['ram_percent']:.1f}%` ({info['ram_used']} / {info['ram_total']})\n"
        f"💾 Disk: `{info['disk_percent']:.1f}%` ({info['disk_used']} / {info['disk_total']})"
    )
