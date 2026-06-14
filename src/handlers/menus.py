"""Inline keyboard menüleri."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Ana menü inline keyboard."""
    keyboard = [
        [
            InlineKeyboardButton("📷 Ekran", callback_data="menu_screen"),
            InlineKeyboardButton("🖥 Sistem", callback_data="menu_system"),
        ],
        [
            InlineKeyboardButton("📁 Dosyalar", callback_data="menu_files"),
            InlineKeyboardButton("🖱 Fare", callback_data="menu_mouse"),
        ],
        [
            InlineKeyboardButton("⌨ Klavye", callback_data="menu_keyboard"),
            InlineKeyboardButton("⚙ Güç", callback_data="menu_power"),
        ],
        [
            InlineKeyboardButton("📦 Uygulamalar", callback_data="menu_apps"),
            InlineKeyboardButton("📋 Pano", callback_data="menu_clipboard"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def screen_menu_keyboard() -> InlineKeyboardMarkup:
    """Ekran menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("📸 Screenshot", callback_data="cmd_screenshot"),
            InlineKeyboardButton("🔴 Canlı Ekran", callback_data="cmd_live"),
        ],
        [
            InlineKeyboardButton("📷 Webcam", callback_data="cmd_webcam"),
            InlineKeyboardButton("🎥 Webcam Canlı", callback_data="cmd_webcam_live"),
        ],
        [
            InlineKeyboardButton("⏹ Durdur Canlı", callback_data="cmd_stoplive"),
            InlineKeyboardButton("⏹ Durdur Webcam", callback_data="cmd_stopwebcam"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def system_menu_keyboard() -> InlineKeyboardMarkup:
    """Sistem menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("📊 Durum", callback_data="cmd_status"),
            InlineKeyboardButton("🏓 Ping", callback_data="cmd_ping"),
        ],
        [
            InlineKeyboardButton("⚙️ İşlemler", callback_data="cmd_processes"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def files_menu_keyboard() -> InlineKeyboardMarkup:
    """Dosya menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("🖥 Desktop", callback_data="cmd_list_desktop"),
            InlineKeyboardButton("📥 Downloads", callback_data="cmd_list_downloads"),
        ],
        [
            InlineKeyboardButton("📄 Documents", callback_data="cmd_list_documents"),
            InlineKeyboardButton("📤 Son İndirilen", callback_data="cmd_send_latest"),
        ],
        [
            InlineKeyboardButton("📂 Desktop Aç", callback_data="cmd_openfolder_desktop"),
            InlineKeyboardButton("📂 Downloads Aç", callback_data="cmd_openfolder_downloads"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def mouse_menu_keyboard() -> InlineKeyboardMarkup:
    """Fare menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("📍 Konum", callback_data="cmd_mouse_pos"),
            InlineKeyboardButton("🖱 Tıkla", callback_data="cmd_mouse_click"),
        ],
        [
            InlineKeyboardButton("🖱 Çift Tık", callback_data="cmd_mouse_dblclick"),
            InlineKeyboardButton("🖱 Sağ Tık", callback_data="cmd_mouse_rightclick"),
        ],
        [
            InlineKeyboardButton("⬆️ Yukarı", callback_data="cmd_mouse_scroll_up"),
            InlineKeyboardButton("⬇️ Aşağı", callback_data="cmd_mouse_scroll_down"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def keyboard_menu_keyboard() -> InlineKeyboardMarkup:
    """Klavye menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("Ctrl+C", callback_data="cmd_hotkey_ctrl_c"),
            InlineKeyboardButton("Ctrl+V", callback_data="cmd_hotkey_ctrl_v"),
        ],
        [
            InlineKeyboardButton("Alt+Tab", callback_data="cmd_hotkey_alt_tab"),
            InlineKeyboardButton("Win+R", callback_data="cmd_hotkey_win_r"),
        ],
        [
            InlineKeyboardButton("Ctrl+Shift+Esc", callback_data="cmd_hotkey_ctrl_shift_esc"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def power_menu_keyboard() -> InlineKeyboardMarkup:
    """Güç menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("🔴 Kapat", callback_data="confirm_shutdown"),
            InlineKeyboardButton("🔄 Yeniden Başlat", callback_data="confirm_restart"),
        ],
        [
            InlineKeyboardButton("😴 Uyku", callback_data="confirm_sleep"),
            InlineKeyboardButton("🔒 Kilitle", callback_data="confirm_lock"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def apps_menu_keyboard() -> InlineKeyboardMarkup:
    """Uygulamalar menüsü."""
    keyboard = [
        [
            InlineKeyboardButton("🌐 Chrome", callback_data="cmd_open_chrome"),
            InlineKeyboardButton("💬 Discord", callback_data="cmd_open_discord"),
        ],
        [
            InlineKeyboardButton("🎵 Spotify", callback_data="cmd_open_spotify"),
            InlineKeyboardButton("🎮 Steam", callback_data="cmd_open_steam"),
        ],
        [
            InlineKeyboardButton("💻 VS Code", callback_data="cmd_open_vscode"),
            InlineKeyboardButton("📝 Notepad", callback_data="cmd_open_notepad"),
        ],
        [InlineKeyboardButton("◀️ Ana Menü", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def confirmation_keyboard(action: str) -> InlineKeyboardMarkup:
    """Onay sistemi keyboard."""
    keyboard = [
        [
            InlineKeyboardButton("✅ Evet", callback_data=f"confirm_yes_{action}"),
            InlineKeyboardButton("❌ Hayır", callback_data=f"confirm_no_{action}"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


HELP_TEXT = """
🤖 **Telegram Remote PC Controller**

**Temel Komutlar:**
/start - Ana menü
/help - Bu yardım mesajı
/ping - Bağlantı testi
/status - Sistem durumu

**Ekran:**
/screenshot - Ekran görüntüsü
/live - Canlı ekran (2sn)
/stoplive - Canlı ekranı durdur
/webcam - Webcam fotoğrafı
/webcam\\_live - Canlı webcam
/stopwebcam - Webcam'i durdur

**Fare:**
/mouse move X Y - Fare taşı
/mouse click - Sol tık
/mouse doubleclick - Çift tık
/mouse rightclick - Sağ tık
/mouse scroll up/down - Kaydır

**Klavye:**
/type METIN - Metin yaz
/hotkey ctrl c - Tuş kombinasyonu

**Güç (onay gerekir):**
/shutdown /restart /sleep /lock

**Uygulamalar:**
/open chrome - Uygulama aç
/close chrome - Uygulama kapat

**Dosyalar:**
/list desktop - Klasör listele
/send DOSYA - Dosya gönder
/send\\_latest - Son indirilen
/openfolder desktop - Klasör aç

**Diğer:**
/clipboard - Panoyu oku
/setclipboard METIN - Panoyu güncelle
/processes - İşlemleri listele
/kill PROCESS - İşlem sonlandır
/openurl URL - URL aç
/explorer - Explorer pencereleri
"""
