"""Güvenlik modülü - yetkilendirme ve erişim kontrolü."""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable, Coroutine

from telegram import Update
from telegram.ext import ContextTypes

from src.config import OWNER_ID
from src.core.logger import logger


def is_owner(user_id: int | None) -> bool:
    """Kullanıcının sahip olup olmadığını kontrol et."""
    if user_id is None:
        return False
    return user_id == OWNER_ID


async def log_unauthorized_access(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Yetkisiz erişim denemesini logla ve sahibe bildir."""
    user = update.effective_user
    if not user:
        return

    username = user.username or "bilinmiyor"
    user_id = user.id
    command = update.message.text if update.message else "callback"

    logger.warning(
        "Yetkisiz erişim: user_id=%s, username=@%s, komut=%s",
        user_id,
        username,
        command,
    )

    # Sahibe bildirim gönder
    try:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=(
                f"⚠️ **Yetkisiz Erişim Denemesi**\n\n"
                f"👤 Kullanıcı: @{username}\n"
                f"🆔 ID: `{user_id}`\n"
                f"📝 İstek: `{command}`"
            ),
            parse_mode="Markdown",
        )
    except Exception as exc:
        logger.error("Yetkisiz erişim bildirimi gönderilemedi: %s", exc)


def owner_required(
    func: Callable[..., Coroutine[Any, Any, Any]],
) -> Callable[..., Coroutine[Any, Any, Any]]:
    """Sadece OWNER_ID'nin erişebileceği decorator."""

    @wraps(func)
    async def wrapper(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        user_id = update.effective_user.id if update.effective_user else None

        if not is_owner(user_id):
            await log_unauthorized_access(update, context)
            if update.message:
                await update.message.reply_text(
                    "⛔ Bu bota erişim yetkiniz yok.",
                )
            elif update.callback_query:
                await update.callback_query.answer(
                    "⛔ Erişim reddedildi.",
                    show_alert=True,
                )
            return None

        return await func(update, context, *args, **kwargs)

    return wrapper
