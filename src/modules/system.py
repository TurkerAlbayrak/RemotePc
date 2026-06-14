"""Sistem bilgisi ve izleme modülü."""

from __future__ import annotations

import asyncio
from typing import Callable, Coroutine

import psutil

from src.config import CPU_ALERT_THRESHOLD, DISK_ALERT_THRESHOLD, MONITOR_INTERVAL
from src.core.logger import logger
from src.utils.helpers import get_system_info


async def get_status_message() -> str:
    """Sistem durumu mesajını oluştur."""
    from src.utils.helpers import format_system_status

    info = get_system_info()
    return format_system_status(info)


async def ping_response() -> str:
    """Ping yanıtı."""
    info = get_system_info()
    return f"🏓 Pong! CPU: {info['cpu_percent']:.1f}% | RAM: {info['ram_percent']:.1f}%"


class SystemMonitor:
    """Arka planda sistem kaynaklarını izler ve uyarı gönderir."""

    def __init__(
        self,
        notify_callback: Callable[[str], Coroutine[None, None, None]] | None = None,
    ) -> None:
        self.notify_callback = notify_callback
        self._running = False
        self._cpu_alert_sent = False
        self._disk_alert_sent = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        """İzlemeyi başlat."""
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._monitor_loop())
        logger.info("Sistem izleme başlatıldı")

    async def stop(self) -> None:
        """İzlemeyi durdur."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Sistem izleme durduruldu")

    async def _monitor_loop(self) -> None:
        """Periyodik izleme döngüsü."""
        while self._running:
            try:
                await self._check_resources()
            except Exception as exc:
                logger.error("Sistem izleme hatası: %s", exc)
            await asyncio.sleep(MONITOR_INTERVAL)

    async def _check_resources(self) -> None:
        """CPU ve disk kullanımını kontrol et."""
        if not self.notify_callback:
            return

        cpu = psutil.cpu_percent(interval=1)
        disk = psutil.disk_usage("C:\\").percent

        if cpu >= CPU_ALERT_THRESHOLD and not self._cpu_alert_sent:
            await self.notify_callback(
                f"🔥 **CPU Uyarısı**\n\nCPU kullanımı %{cpu:.1f} seviyesine ulaştı!"
            )
            self._cpu_alert_sent = True
        elif cpu < CPU_ALERT_THRESHOLD - 10:
            self._cpu_alert_sent = False

        if disk >= DISK_ALERT_THRESHOLD and not self._disk_alert_sent:
            await self.notify_callback(
                f"💾 **Disk Uyarısı**\n\nDisk kullanımı %{disk:.1f} seviyesine ulaştı!"
            )
            self._disk_alert_sent = True
        elif disk < DISK_ALERT_THRESHOLD - 5:
            self._disk_alert_sent = False
