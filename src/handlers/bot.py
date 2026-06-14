"""Telegram bot ana modülü."""

from __future__ import annotations

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from src.config import BOT_TOKEN, OWNER_ID, validate_config
from src.core.logger import logger
from src.handlers import callbacks, commands
from src.modules.notifications import NotificationService
from src.modules.system import SystemMonitor


class RemotePCBot:
    """Telegram Remote PC Controller bot sınıfı."""

    def __init__(self) -> None:
        self.app: Application | None = None
        self.monitor: SystemMonitor | None = None
        self.notifications: NotificationService | None = None

    def build(self) -> Application:
        """Bot uygulamasını oluştur ve handler'ları kaydet."""
        errors = validate_config()
        if errors:
            for err in errors:
                logger.error(err)
            raise RuntimeError("Yapılandırma hatası: " + "; ".join(errors))

        self.app = Application.builder().token(BOT_TOKEN).build()

        # Bildirim servisi
        async def send_notification(message: str) -> None:
            if self.app and self.app.bot:
                await self.app.bot.send_message(
                    chat_id=OWNER_ID,
                    text=message,
                    parse_mode="Markdown",
                )

        self.notifications = NotificationService(send_notification)
        self.monitor = SystemMonitor(send_notification)

        # ─── Komut handler'ları ─────────────────────────────────────
        handlers = [
            ("start", commands.cmd_start),
            ("help", commands.cmd_help),
            ("ping", commands.cmd_ping),
            ("status", commands.cmd_status),
            ("screenshot", commands.cmd_screenshot),
            ("live", commands.cmd_live),
            ("stoplive", commands.cmd_stoplive),
            ("webcam", commands.cmd_webcam),
            ("webcam_live", commands.cmd_webcam_live),
            ("stopwebcam", commands.cmd_stopwebcam),
            ("shutdown", commands.cmd_shutdown),
            ("restart", commands.cmd_restart),
            ("sleep", commands.cmd_sleep),
            ("lock", commands.cmd_lock),
            ("mouse", commands.cmd_mouse),
            ("type", commands.cmd_type),
            ("hotkey", commands.cmd_hotkey),
            ("open", commands.cmd_open),
            ("close", commands.cmd_close),
            ("list", commands.cmd_list),
            ("send", commands.cmd_send),
            ("send_latest", commands.cmd_send_latest),
            ("clipboard", commands.cmd_clipboard),
            ("setclipboard", commands.cmd_setclipboard),
            ("processes", commands.cmd_processes),
            ("kill", commands.cmd_kill),
            ("openfolder", commands.cmd_openfolder),
            ("explorer", commands.cmd_explorer),
            ("openurl", commands.cmd_openurl),
        ]

        for command, handler in handlers:
            self.app.add_handler(CommandHandler(command, handler))

        # Callback query handler (inline keyboard)
        self.app.add_handler(CallbackQueryHandler(callbacks.handle_callback))

        # Dosya alma handler
        self.app.add_handler(
            MessageHandler(filters.Document.ALL, commands.handle_document)
        )

        logger.info("Bot handler'ları kaydedildi (%d komut)", len(handlers))
        return self.app

    async def on_startup(self) -> None:
        """Bot başlatıldığında çalışacak işlemler."""
        logger.info("Agent başlatılıyor...")
        if self.notifications:
            await self.notifications.agent_started()
        if self.monitor:
            await self.monitor.start()

    async def on_shutdown(self) -> None:
        """Bot kapatılırken temizlik."""
        logger.info("Agent kapatılıyor...")
        if self.monitor:
            await self.monitor.stop()

    def run(self) -> None:
        """Botu çalıştır (blocking)."""
        app = self.build()

        async def post_init(application: Application) -> None:
            await self.on_startup()

        async def post_shutdown(application: Application) -> None:
            await self.on_shutdown()

        app.post_init = post_init
        app.post_shutdown = post_shutdown

        logger.info("Bot polling başlatılıyor...")
        app.run_polling(
            allowed_updates=["message", "callback_query"],
            drop_pending_updates=True,
        )
