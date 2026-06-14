"""Telegram komut handler'ları."""

from __future__ import annotations

import asyncio
import io
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

from src.config import LIVE_SCREEN_INTERVAL, OWNER_ID, WEBCAM_LIVE_INTERVAL
from src.core.logger import logger
from src.core.rate_limiter import rate_limiter
from src.core.security import owner_required
from src.handlers.menus import (
    HELP_TEXT,
    confirmation_keyboard,
    main_menu_keyboard,
)
from src.modules import (
    apps,
    clipboard,
    explorer,
    files,
    keyboard_control,
    mouse_control,
    power,
    processes,
    screenshot,
    system,
    webcam,
)


def _check_rate_limit(update: Update) -> bool:
    """Rate limit kontrolü."""
    user_id = update.effective_user.id if update.effective_user else 0
    if not rate_limiter.is_allowed(user_id):
        return False
    return True


async def _reply_rate_limited(update: Update) -> None:
    """Rate limit mesajı gönder."""
    if update.message:
        await update.message.reply_text(
            "⏳ Çok fazla komut gönderdiniz. Lütfen biraz bekleyin.",
        )


# ─── Temel Komutlar ───────────────────────────────────────────────


@owner_required
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ana menü."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    await update.message.reply_text(
        "🤖 **Remote PC Controller**\n\n"
        "Bilgisayarınızı uzaktan kontrol etmeye hazır!\n"
        "Aşağıdaki menüyü kullanın veya /help ile komutları görün.",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown",
    )


@owner_required
async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Yardım mesajı."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


@owner_required
async def cmd_ping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ping testi."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    result = await system.ping_response()
    await update.message.reply_text(result)


@owner_required
async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sistem durumu."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    msg = await system.get_status_message()
    await update.message.reply_text(msg, parse_mode="Markdown")


# ─── Ekran Komutları ──────────────────────────────────────────────


@owner_required
async def cmd_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ekran görüntüsü al."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    await update.message.reply_text("📸 Ekran görüntüsü alınıyor...")
    try:
        img_bytes = screenshot.take_screenshot(show_cursor=False)
        await update.message.reply_photo(
            photo=io.BytesIO(img_bytes),
            caption="📸 Ekran görüntüsü",
        )
    except Exception as exc:
        logger.error("Screenshot hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


@owner_required
async def cmd_live(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Canlı ekran akışı başlat."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    if context.user_data.get("live_screen_active"):
        await update.message.reply_text("⚠️ Canlı ekran zaten aktif. /stoplive ile durdurun.")
        return

    context.user_data["live_screen_active"] = True
    await update.message.reply_text(
        f"🔴 Canlı ekran başlatıldı ({LIVE_SCREEN_INTERVAL}s aralık).\n/stoplive ile durdurun."
    )

    async def live_loop() -> None:
        chat_id = update.effective_chat.id
        while context.user_data.get("live_screen_active"):
            try:
                img_bytes = screenshot.take_screenshot_jpeg(quality=50)
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=io.BytesIO(img_bytes),
                    caption="🔴 Canlı",
                )
            except Exception as exc:
                logger.error("Canlı ekran hatası: %s", exc)
            await asyncio.sleep(LIVE_SCREEN_INTERVAL)

    task = asyncio.create_task(live_loop())
    context.user_data["live_screen_task"] = task


@owner_required
async def cmd_stoplive(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Canlı ekranı durdur."""
    context.user_data["live_screen_active"] = False
    task = context.user_data.pop("live_screen_task", None)
    if task:
        task.cancel()
    await update.message.reply_text("⏹ Canlı ekran durduruldu.")


@owner_required
async def cmd_webcam(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Webcam fotoğrafı."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    await update.message.reply_text("📷 Webcam fotoğrafı çekiliyor...")
    try:
        img_bytes = webcam.capture_webcam()
        await update.message.reply_photo(
            photo=io.BytesIO(img_bytes),
            caption="📷 Webcam",
        )
    except Exception as exc:
        logger.error("Webcam hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


@owner_required
async def cmd_webcam_live(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Canlı webcam akışı."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    if context.user_data.get("webcam_live_active"):
        await update.message.reply_text("⚠️ Webcam canlı zaten aktif.")
        return

    context.user_data["webcam_live_active"] = True
    await update.message.reply_text("🎥 Webcam canlı başlatıldı. /stopwebcam ile durdurun.")

    async def webcam_loop() -> None:
        chat_id = update.effective_chat.id
        while context.user_data.get("webcam_live_active"):
            try:
                img_bytes = webcam.capture_webcam()
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=io.BytesIO(img_bytes),
                    caption="🎥 Webcam Canlı",
                )
            except Exception as exc:
                logger.error("Webcam canlı hatası: %s", exc)
                break
            await asyncio.sleep(WEBCAM_LIVE_INTERVAL)

    task = asyncio.create_task(webcam_loop())
    context.user_data["webcam_live_task"] = task


@owner_required
async def cmd_stopwebcam(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Webcam canlıyı durdur."""
    context.user_data["webcam_live_active"] = False
    task = context.user_data.pop("webcam_live_task", None)
    if task:
        task.cancel()
    await update.message.reply_text("⏹ Webcam canlı durduruldu.")


# ─── Güç Komutları ────────────────────────────────────────────────


@owner_required
async def cmd_shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Bilgisayarı kapat (onay gerekir)."""
    await update.message.reply_text(
        "🔴 Bilgisayarı kapatmak istediğinize emin misiniz?",
        reply_markup=confirmation_keyboard("shutdown"),
    )


@owner_required
async def cmd_restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Bilgisayarı yeniden başlat (onay gerekir)."""
    await update.message.reply_text(
        "🔄 Bilgisayarı yeniden başlatmak istediğinize emin misiniz?",
        reply_markup=confirmation_keyboard("restart"),
    )


@owner_required
async def cmd_sleep(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Uyku modu (onay gerekir)."""
    await update.message.reply_text(
        "😴 Bilgisayarı uyku moduna almak istediğinize emin misiniz?",
        reply_markup=confirmation_keyboard("sleep"),
    )


@owner_required
async def cmd_lock(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ekranı kilitle (onay gerekir)."""
    await update.message.reply_text(
        "🔒 Ekranı kilitlemek istediğinize emin misiniz?",
        reply_markup=confirmation_keyboard("lock"),
    )


# ─── Fare Komutları ─────────────────────────────────────────────────


@owner_required
async def cmd_mouse(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Fare kontrol komutları."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    args = context.args or []
    if not args:
        result = mouse_control.get_position_message()
        await update.message.reply_text(result)
        return

    action = args[0].lower()

    try:
        if action == "move" and len(args) >= 3:
            x, y = int(args[1]), int(args[2])
            result = mouse_control.move_mouse(x, y)
        elif action == "click":
            result = mouse_control.click_mouse()
        elif action == "doubleclick":
            result = mouse_control.double_click()
        elif action == "rightclick":
            result = mouse_control.right_click()
        elif action == "scroll" and len(args) >= 2:
            direction = args[1].lower()
            if direction == "up":
                result = mouse_control.scroll_up()
            elif direction == "down":
                result = mouse_control.scroll_down()
            else:
                result = "❌ Kullanım: /mouse scroll up|down"
        else:
            result = (
                "🖱 **Fare Komutları:**\n"
                "/mouse move X Y\n"
                "/mouse click\n"
                "/mouse doubleclick\n"
                "/mouse rightclick\n"
                "/mouse scroll up|down"
            )
        await update.message.reply_text(result, parse_mode="Markdown")
    except ValueError:
        await update.message.reply_text("❌ Koordinatlar sayı olmalı: /mouse move 100 200")
    except Exception as exc:
        logger.error("Fare hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


# ─── Klavye Komutları ─────────────────────────────────────────────


@owner_required
async def cmd_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Metin yaz."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    text = " ".join(context.args or [])
    if not text:
        await update.message.reply_text("❌ Kullanım: /type Merhaba Dünya")
        return

    try:
        result = keyboard_control.type_text(text)
        await update.message.reply_text(result, parse_mode="Markdown")
    except Exception as exc:
        logger.error("Type hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


@owner_required
async def cmd_hotkey(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Hotkey gönder."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    keys = context.args or []
    if not keys:
        await update.message.reply_text("❌ Kullanım: /hotkey ctrl c")
        return

    try:
        result = keyboard_control.press_hotkey(*keys)
        await update.message.reply_text(result, parse_mode="Markdown")
    except Exception as exc:
        logger.error("Hotkey hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


# ─── Uygulama Komutları ─────────────────────────────────────────────


@owner_required
async def cmd_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Uygulama aç."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    app_name = " ".join(context.args or [])
    if not app_name:
        result = apps.list_available_apps()
    else:
        result = apps.open_app(app_name)
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_close(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Uygulama kapat."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    app_name = " ".join(context.args or [])
    if not app_name:
        await update.message.reply_text("❌ Kullanım: /close chrome")
        return

    result = apps.close_app(app_name)
    await update.message.reply_text(result, parse_mode="Markdown")


# ─── Dosya Komutları ──────────────────────────────────────────────


@owner_required
async def cmd_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Klasör listele."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    folder = " ".join(context.args or ["desktop"])
    result = files.list_folder(folder)
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_send(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Dosya gönder."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    filename = " ".join(context.args or [])
    if not filename:
        await update.message.reply_text("❌ Kullanım: /send dosya_adi.txt")
        return

    file_path = files.find_file_in_folders(filename)
    if not file_path:
        await update.message.reply_text(f"❌ Dosya bulunamadı: `{filename}`", parse_mode="Markdown")
        return

    valid, msg = files.validate_file_for_send(file_path)
    if not valid:
        await update.message.reply_text(msg, parse_mode="Markdown")
        return

    try:
        await update.message.reply_document(
            document=open(msg, "rb"),
            filename=file_path.name,
            caption=f"📄 {file_path.name}",
        )
    except Exception as exc:
        logger.error("Dosya gönderme hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


@owner_required
async def cmd_send_latest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Son indirilen dosyayı gönder."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    file_path = files.get_latest_download()
    if not file_path:
        await update.message.reply_text("❌ Downloads klasöründe dosya bulunamadı.")
        return

    valid, msg = files.validate_file_for_send(file_path)
    if not valid:
        await update.message.reply_text(msg, parse_mode="Markdown")
        return

    try:
        await update.message.reply_document(
            document=open(msg, "rb"),
            filename=file_path.name,
            caption=f"📄 Son indirilen: {file_path.name}",
        )
    except Exception as exc:
        await update.message.reply_text(f"❌ Hata: {exc}")


@owner_required
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Telegram'dan gelen dosyayı kaydet."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    document = update.message.document
    if not document:
        return

    try:
        file = await document.get_file()
        file_bytes = await file.download_as_bytearray()
        result = files.save_telegram_file(bytes(file_bytes), document.file_name or "dosya")
        await update.message.reply_text(result, parse_mode="Markdown")
    except Exception as exc:
        logger.error("Dosya kaydetme hatası: %s", exc)
        await update.message.reply_text(f"❌ Hata: {exc}")


# ─── Pano Komutları ───────────────────────────────────────────────


@owner_required
async def cmd_clipboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Panoyu oku."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    result = clipboard.get_clipboard()
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_setclipboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Panoyu güncelle."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    text = " ".join(context.args or [])
    if not text:
        await update.message.reply_text("❌ Kullanım: /setclipboard metin")
        return

    result = clipboard.set_clipboard(text)
    await update.message.reply_text(result)


# ─── Süreç Komutları ──────────────────────────────────────────────


@owner_required
async def cmd_processes(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """İşlemleri listele."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    result = processes.list_processes()
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_kill(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """İşlem sonlandır."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    process_name = " ".join(context.args or [])
    if not process_name:
        await update.message.reply_text("❌ Kullanım: /kill chrome")
        return

    result = processes.kill_process(process_name)
    await update.message.reply_text(result, parse_mode="Markdown")


# ─── Explorer Komutları ───────────────────────────────────────────


@owner_required
async def cmd_openfolder(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Klasör aç."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    folder = " ".join(context.args or ["desktop"])
    result = explorer.open_folder(folder)
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_explorer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Explorer pencerelerini listele."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return
    result = explorer.list_explorer_windows()
    await update.message.reply_text(result, parse_mode="Markdown")


@owner_required
async def cmd_openurl(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """URL aç."""
    if not _check_rate_limit(update):
        await _reply_rate_limited(update)
        return

    url = " ".join(context.args or [])
    if not url:
        await update.message.reply_text("❌ Kullanım: /openurl https://google.com")
        return

    result = explorer.open_url(url)
    await update.message.reply_text(result, parse_mode="Markdown")
