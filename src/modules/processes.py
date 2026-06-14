"""Süreç yönetimi modülü."""

from __future__ import annotations

import psutil

from src.core.logger import logger
from src.utils.helpers import format_bytes


def list_processes(limit: int = 25) -> str:
    """Çalışan işlemleri listele (CPU kullanımına göre sıralı)."""
    processes: list[tuple[str, int, float, str]] = []

    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            info = proc.info
            mem = info.get("memory_info")
            mem_str = format_bytes(mem.rss) if mem else "—"
            processes.append((
                info["name"] or "unknown",
                info["pid"],
                info.get("cpu_percent") or 0.0,
                mem_str,
            ))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # CPU'ya göre sırala
    processes.sort(key=lambda x: x[2], reverse=True)
    top = processes[:limit]

    lines = ["⚙️ **Çalışan İşlemler** (CPU sıralı)\n"]
    for name, pid, cpu, mem in top:
        lines.append(f"• `{name}` (PID: {pid}) | CPU: {cpu:.1f}% | RAM: {mem}")

    lines.append(f"\nToplam: {len(processes)} işlem")
    return "\n".join(lines)


def kill_process(process_name: str) -> str:
    """İşlemi adına göre sonlandır."""
    target = process_name.lower().strip()
    if not target.endswith(".exe"):
        target_exe = f"{target}.exe"
    else:
        target_exe = target

    killed = 0
    errors: list[str] = []

    for proc in psutil.process_iter(["pid", "name"]):
        try:
            name = (proc.info["name"] or "").lower()
            if name == target_exe or name == target:
                proc.terminate()
                killed += 1
                logger.info("İşlem sonlandırıldı: %s (PID: %s)", name, proc.info["pid"])
        except psutil.AccessDenied:
            errors.append(f"Erişim reddedildi: {proc.info.get('name')}")
        except psutil.NoSuchProcess:
            continue

    if killed:
        msg = f"✅ `{process_name}`: {killed} işlem sonlandırıldı."
        if errors:
            msg += f"\n⚠️ {len(errors)} işlem sonlandırılamadı (yetki gerekli)."
        return msg

    return f"⚠️ `{process_name}` adlı çalışan işlem bulunamadı."
