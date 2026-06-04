# utils.py
import logging
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


def ensure_data_structures(context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Make sure shared structures for tickets exist.
    """
    context.bot_data.setdefault("active_tickets", {})  # admin_id -> user_id (telegram_id)


def classify_message(message):
    """
    Helper: detect message type and a short content summary.
    """
    if message.text:
        return "text", message.text.strip()
    if message.photo:
        return "photo", "[Photo]"
    if message.document:
        filename = message.document.file_name or "document"
        return "document", f"[Document: {filename}]"
    if message.video:
        return "video", "[Video]"
    if message.audio:
        return "audio", "[Audio]"
    if message.voice:
        return "voice", "[Voice message]"
    if message.sticker:
        return "sticker", "[Sticker]"
    return "unknown", "[Unsupported message type]"
