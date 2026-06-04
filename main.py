# main.py
import logging
import os

from dotenv import load_dotenv
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from user_handlers import start, handle_message, button_handler
from admin_handlers import (
    admin_panel,
    list_clients_cmd,
    open_ticket,
    close_ticket,
    show_history,
)
from db import init_db

# ===========================
#   CONFIG & LOGGING
# ===========================

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("❌ BOT_TOKEN not found in .env file!")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ===========================
#        MAIN ENTRY
# ===========================

def main() -> None:
    # Initialize DB (create tables if needed)
    init_db()

    # Build the application (python-telegram-bot v20 style)
    app = Application.builder().token(TOKEN).build()

    # === Commands ===
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("clients", list_clients_cmd))
    app.add_handler(CommandHandler("open", open_ticket))
    app.add_handler(CommandHandler("close", close_ticket))
    app.add_handler(CommandHandler("history", show_history))

    # === Messages (non-commands) ===
    app.add_handler(MessageHandler(~filters.COMMAND, handle_message))

    # === Button callbacks ===
    app.add_handler(CallbackQueryHandler(button_handler))

    logger.info("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
