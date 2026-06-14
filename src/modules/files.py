"""Dosya yönetimi modülü."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from src.config import DOWNLOADS_DIR, FOLDER_MAP, MAX_FILE_SIZE_BYTES
from src.core.logger import logger
from src.utils.helpers import format_bytes


def list_folder(folder_name: str) -> str:
    """Klasör içeriğini listele."""
    folder_key = folder_name.lower().strip()
    folder_path = FOLDER_MAP.get(folder_key)

    if not folder_path:
        available = ", ".join(FOLDER_MAP.keys())
        return f"❌ Bilinmeyen klasör: `{folder_name}`\n\nMevcut: {available}"

    if not folder_path.exists():
        return f"❌ Klasör bulunamadı: `{folder_path}`"

    items: list[tuple[str, str, str, bool]] = []
    try:
        for entry in sorted(folder_path.iterdir(), key=lambda e: e.stat().st_mtime, reverse=True):
            stat = entry.stat()
            size = format_bytes(stat.st_size) if entry.is_file() else "—"
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            items.append((entry.name, size, modified, entry.is_dir()))
    except PermissionError:
        return f"❌ Klasöre erişim reddedildi: `{folder_path}`"

    if not items:
        return f"📁 `{folder_key}` klasörü boş."

    lines = [f"📁 **{folder_key.title()}** (`{folder_path}`)\n"]
    for name, size, modified, is_dir in items[:30]:
        icon = "📂" if is_dir else "📄"
        lines.append(f"{icon} `{name}` | {size} | {modified}")

    if len(items) > 30:
        lines.append(f"\n... ve {len(items) - 30} dosya daha")

    return "\n".join(lines)


def get_file_path(folder_name: str, filename: str) -> Path | None:
    """Klasördeki dosyanın tam yolunu bul."""
    folder_key = folder_name.lower().strip()
    folder_path = FOLDER_MAP.get(folder_key)

    if not folder_path or not folder_path.exists():
        return None

    file_path = folder_path / filename
    if file_path.exists() and file_path.is_file():
        return file_path

    # Sadece dosya adı ile ara (alt klasörlerde değil)
    for entry in folder_path.iterdir():
        if entry.is_file() and entry.name.lower() == filename.lower():
            return entry

    return None


def find_file_in_folders(filename: str) -> Path | None:
    """Tüm bilinen klasörlerde dosya ara."""
    for folder_path in FOLDER_MAP.values():
        if not folder_path.exists():
            continue
        file_path = folder_path / filename
        if file_path.exists() and file_path.is_file():
            return file_path
        for entry in folder_path.iterdir():
            if entry.is_file() and entry.name.lower() == filename.lower():
                return entry
    return None


def validate_file_for_send(file_path: Path) -> tuple[bool, str]:
    """Dosyanın gönderilebilir olup olmadığını kontrol et."""
    if not file_path.exists():
        return False, f"❌ Dosya bulunamadı: `{file_path.name}`"

    if not file_path.is_file():
        return False, f"❌ Bu bir dosya değil: `{file_path.name}`"

    size = file_path.stat().st_size
    if size > MAX_FILE_SIZE_BYTES:
        return False, (
            f"❌ Dosya çok büyük: {format_bytes(size)}\n"
            f"Maksimum: {format_bytes(MAX_FILE_SIZE_BYTES)}"
        )

    return True, str(file_path)


def get_latest_download() -> Path | None:
    """Downloads klasöründeki en son dosyayı bul."""
    if not DOWNLOADS_DIR.exists():
        return None

    files = [
        f for f in DOWNLOADS_DIR.iterdir()
        if f.is_file() and not f.name.startswith(".")
    ]

    if not files:
        return None

    return max(files, key=lambda f: f.stat().st_mtime)


def save_telegram_file(file_bytes: bytes, filename: str) -> str:
    """Telegram'dan gelen dosyayı Downloads'a kaydet."""
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

    # Aynı isimde dosya varsa numara ekle
    dest = DOWNLOADS_DIR / filename
    counter = 1
    while dest.exists():
        stem = Path(filename).stem
        suffix = Path(filename).suffix
        dest = DOWNLOADS_DIR / f"{stem}_{counter}{suffix}"
        counter += 1

    dest.write_bytes(file_bytes)
    logger.info("Dosya kaydedildi: %s", dest)
    return f"✅ Dosya kaydedildi:\n`{dest}`"
