"""Inline keyboard callback handler'ları."""

from __future__ import annotations

import asyncio
import io
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

from src.config import LIVE_SCREEN_INTERVAL, WEBCAM_LIVE_INTERVAL
from src.core.logger import logger
from src.core.security import owner_required
from src.handlers.menus import (
    apps_menu_keyboard,
    files_menu_keyboard,
    keyboard_menu_keyboard,
    main_menu_keyboard,
    mouse_menu_keyboard,
    power_menu_keyboard,
    screen_menu_keyboard,
    system_menu_keyboard,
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


@owner_required
async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Tüm inline keyboard callback'lerini işle."""
    query = update.callback_query
    await query.answer()

    data = query.data or ""

    # ─── Menü navigasyonu ─────────────────────────────────────────
    menu_handlers = {
        "menu_main": ("🤖 **Ana Menü**", main_menu_keyboard),
        "menu_screen": ("📷 **Ekran Kontrolü**", screen_menu_keyboard),
        "menu_system": ("🖥 **Sistem**", system_menu_keyboard),
        "menu_files": ("📁 **Dosyalar**", files_menu_keyboard),
        "menu_mouse": ("🖱 **Fare Kontrolü**", mouse_menu_keyboard),
        "menu_keyboard": ("⌨ **Klavye**", keyboard_menu_keyboard),
        "menu_power": ("⚙ **Güç Yönetimi**", power_menu_keyboard),
        "menu_apps": ("📦 **Uygulamalar**", apps_menu_keyboard),
        "menu_clipboard": ("📋 **Pano**", None),
    }

    if data in menu_handlers:
        text, keyboard_fn = menu_handlers[data]
        if data == "menu_clipboard":
            result = clipboard.get_clipboard()
            await query.edit_message_text(result, parse_mode="Markdown")
            return
        kb = keyboard_fn() if keyboard_fn else main_menu_keyboard()
        await query.edit_message_text(text, reply_markup=kb, parse_mode="Markdown")
        return

    # ─── Onay sistemi ─────────────────────────────────────────────
    if data.startswith("confirm_yes_"):
        action = data.replace("confirm_yes_", "")
        action_map = {
            "shutdown": power.shutdown_system,
            "restart": power.restart_system,
            "sleep": power.sleep_system,
            "lock": power.lock_system,
        }
        func = action_map.get(action)
        if func:
            result = func()
            await query.edit_message_text(result)
        return

    if data.startswith("confirm_no_"):
        await query.edit_message_text("❌ İşlem iptal edildi.")
        return

    if data.startswith("confirm_"):
        action = data.replace("confirm_", "")
        from src.handlers.menus import confirmation_keyboard

        messages = {
            "shutdown": "🔴 Bilgisayarı kapatmak istediğinize emin misiniz?",
            "restart": "🔄 Bilgisayarı yeniden başlatmak istediğinize emin misiniz?",
            "sleep": "😴 Bilgisayarı uyku moduna almak istediğinize emin misiniz?",
            "lock": "🔒 Ekranı kilitlemek istediğinize emin misiniz?",
        }
        msg = messages.get(action, "Bu işlemi onaylıyor musunuz?")
        await query.edit_message_text(msg, reply_markup=confirmation_keyboard(action))
        return

    # ─── Komut callback'leri ──────────────────────────────────────
    try:
        await _execute_command_callback(query, context, data)
    except Exception as exc:
        logger.error("Callback hatası [%s]: %s", data, exc)
        await query.edit_message_text(f"❌ Hata: {exc}")


async def _execute_command_callback(
    query: Any,
    context: ContextTypes.DEFAULT_TYPE,
    data: str,
) -> None:
    """Komut callback'lerini çalıştır."""
    chat_id = query.message.chat_id

    # Ekran komutları
    if data == "cmd_screenshot":
        await query.edit_message_text("📸 Ekran görüntüsü alınıyor...")
        img_bytes = screenshot.take_screenshot()
        await context.bot.send_photo(chat_id=chat_id, photo=io.BytesIO(img_bytes), caption="📸 Ekran görüntüsü")
        return

    if data == "cmd_live":
        if context.user_data.get("live_screen_active"):
            await query.edit_message_text("⚠️ Canlı ekran zaten aktif.")
            return
        context.user_data["live_screen_active"] = True
        await query.edit_message_text(f"🔴 Canlı ekran başlatıldı.")

        async def live_loop() -> None:
            while context.user_data.get("live_screen_active"):
                try:
                    img_bytes = screenshot.take_screenshot_jpeg(quality=50)
                    await context.bot.send_photo(chat_id=chat_id, photo=io.BytesIO(img_bytes))
                except Exception as exc:
                    logger.error("Canlı ekran: %s", exc)
                await asyncio.sleep(LIVE_SCREEN_INTERVAL)

        context.user_data["live_screen_task"] = asyncio.create_task(live_loop())
        return

    if data == "cmd_stoplive":
        context.user_data["live_screen_active"] = False
        task = context.user_data.pop("live_screen_task", None)
        if task:
            task.cancel()
        await query.edit_message_text("⏹ Canlı ekran durduruldu.")
        return

    if data == "cmd_webcam":
        await query.edit_message_text("📷 Webcam fotoğrafı çekiliyor...")
        img_bytes = webcam.capture_webcam()
        await context.bot.send_photo(chat_id=chat_id, photo=io.BytesIO(img_bytes), caption="📷 Webcam")
        return

    if data == "cmd_webcam_live":
        if context.user_data.get("webcam_live_active"):
            await query.edit_message_text("⚠️ Webcam canlı zaten aktif.")
            return
        context.user_data["webcam_live_active"] = True
        await query.edit_message_text("🎥 Webcam canlı başlatıldı.")

        async def webcam_loop() -> None:
            while context.user_data.get("webcam_live_active"):
                try:
                    img_bytes = webcam.capture_webcam()
                    await context.bot.send_photo(chat_id=chat_id, photo=io.BytesIO(img_bytes))
                except Exception as exc:
                    logger.error("Webcam canlı: %s", exc)
                    break
                await asyncio.sleep(WEBCAM_LIVE_INTERVAL)

        context.user_data["webcam_live_task"] = asyncio.create_task(webcam_loop())
        return

    if data == "cmd_stopwebcam":
        context.user_data["webcam_live_active"] = False
        task = context.user_data.pop("webcam_live_task", None)
        if task:
            task.cancel()
        await query.edit_message_text("⏹ Webcam canlı durduruldu.")
        return

    # Sistem komutları
    if data == "cmd_status":
        msg = await system.get_status_message()
        await query.edit_message_text(msg, parse_mode="Markdown")
        return

    if data == "cmd_ping":
        result = await system.ping_response()
        await query.edit_message_text(result)
        return

    if data == "cmd_processes":
        result = processes.list_processes()
        await query.edit_message_text(result, parse_mode="Markdown")
        return

    # Dosya komutları
    folder_map = {
        "cmd_list_desktop": "desktop",
        "cmd_list_downloads": "downloads",
        "cmd_list_documents": "documents",
        "cmd_openfolder_desktop": "desktop",
        "cmd_openfolder_downloads": "downloads",
    }

    if data in ("cmd_list_desktop", "cmd_list_downloads", "cmd_list_documents"):
        result = files.list_folder(folder_map[data])
        await query.edit_message_text(result, parse_mode="Markdown")
        return

    if data in ("cmd_openfolder_desktop", "cmd_openfolder_downloads"):
        result = explorer.open_folder(folder_map[data])
        await query.edit_message_text(result, parse_mode="Markdown")
        return

    if data == "cmd_send_latest":
        file_path = files.get_latest_download()
        if not file_path:
            await query.edit_message_text("❌ Downloads klasöründe dosya yok.")
            return
        valid, path = files.validate_file_for_send(file_path)
        if not valid:
            await query.edit_message_text(path, parse_mode="Markdown")
            return
        await context.bot.send_document(
            chat_id=chat_id,
            document=open(path, "rb"),
            filename=file_path.name,
        )
        await query.edit_message_text(f"✅ Gönderildi: {file_path.name}")
        return

    # Fare komutları
    mouse_map = {
        "cmd_mouse_pos": lambda: mouse_control.get_position_message(),
        "cmd_mouse_click": mouse_control.click_mouse,
        "cmd_mouse_dblclick": mouse_control.double_click,
        "cmd_mouse_rightclick": mouse_control.right_click,
        "cmd_mouse_scroll_up": mouse_control.scroll_up,
        "cmd_mouse_scroll_down": mouse_control.scroll_down,
    }
    if data in mouse_map:
        result = mouse_map[data]()
        await query.edit_message_text(result)
        return

    # Klavye hotkey'leri
    hotkey_map = {
        "cmd_hotkey_ctrl_c": ("ctrl", "c"),
        "cmd_hotkey_ctrl_v": ("ctrl", "v"),
        "cmd_hotkey_alt_tab": ("alt", "tab"),
        "cmd_hotkey_win_r": ("win", "r"),
        "cmd_hotkey_ctrl_shift_esc": ("ctrl", "shift", "esc"),
    }
    if data in hotkey_map:
        result = keyboard_control.press_hotkey(*hotkey_map[data])
        await query.edit_message_text(result, parse_mode="Markdown")
        return

    # Uygulama açma
    if data.startswith("cmd_open_"):
        app_name = data.replace("cmd_open_", "")
        result = apps.open_app(app_name)
        await query.edit_message_text(result, parse_mode="Markdown")
        return

    await query.edit_message_text(f"⚠️ Bilinmeyen komut: {data}")
