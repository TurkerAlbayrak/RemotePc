"""Sistem bildirimleri modülü."""

from __future__ import annotations

from typing import Callable, Coroutine

from src.core.logger import logger


class NotificationService:
    """Telegram üzerinden sistem bildirimleri gönderir."""

    def __init__(
        self,
        send_callback: Callable[[str], Coroutine[None, None, None]] | None = None,
    ) -> None:
        self.send_callback = send_callback

    async def notify(self, message: str) -> None:
        """Bildirim gönder."""
        if not self.send_callback:
            logger.warning("Bildirim callback tanımlı değil")
            return
        try:
            await self.send_callback(message)
            logger.info("Bildirim gönderildi: %s", message[:50])
        except Exception as exc:
            logger.error("Bildirim gönderilemedi: %s", exc)

    async def agent_started(self) -> None:
        await self.notify("🟢 **Agent başlatıldı**\n\nBilgisayarınız uzaktan kontrol edilmeye hazır.")

    async def agent_restarted(self) -> None:
        await self.notify("🔄 **Agent yeniden başlatıldı**")

    async def computer_started(self) -> None:
        await self.notify("💻 **Bilgisayar açıldı**\n\nAgent otomatik olarak başlatıldı.")

    async def computer_shutting_down(self) -> None:
        await self.notify("🔴 **Bilgisayar kapatılıyor...**")

    async def unauthorized_access(self, username: str, user_id: int) -> None:
        await self.notify(
            f"⚠️ **Yetkisiz Erişim**\n\n"
            f"👤 @{username}\n🆔 `{user_id}`"
        )
