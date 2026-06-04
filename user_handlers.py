# user_handlers.py
import logging
from telegram import Update
from telegram.ext import ContextTypes

from config import ADMIN_IDS
from constants import (
    LANG_CALLBACK_PREFIX,
    LANG_EN,
    CALLBACK_GO_BACK,
    CALLBACK_BOOK_MEETUP,
    CALLBACK_COURT_CASE,
    CALLBACK_LAND_CASE,
    CALLBACK_REGIS_CASE,
    CALLBACK_REQ_CALL,
    CALLBACK_REQ_LOCA,
)
from texts import TEXTS
from i18n import get_user_lang, t
from keyboards import (
    language_keyboard,
    main_menu_keyboard,
    back_home_keyboard,
    back_button_keyboard,
)
from db import (
    get_or_create_client,
    get_client_by_telegram_id,
    update_client_lang,
    update_client_last_menu_choice,
    get_last_messages_for_summary,
    log_message,
)
from utils import ensure_data_structures, classify_message
from admin_handlers import handle_admin_inline

logger = logging.getLogger(__name__)


async def send_language_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Ask user to choose a language on first contact.
    """
    await update.message.reply_text(
        TEXTS[LANG_EN]["language_prompt"],
        reply_markup=language_keyboard(),
        parse_mode="Markdown",
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /start command handler.
    If language not chosen yet, ask for it.
    Otherwise, show main menu in the chosen language.
    """
    ensure_data_structures(context)

    if "lang" not in context.user_data:
        await send_language_prompt(update, context)
        return

    await update.message.reply_text(
        t(context, "start"),
        reply_markup=main_menu_keyboard(context),
        parse_mode="Markdown",
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Main message handler for all non-command messages.
    - If ADMIN: forwards text/media to the currently open ticket client.
    - If CLIENT: auto-replies, stores conversation, and forwards text/media to admins.
    """
    ensure_data_structures(context)
    message = update.message
    user = update.effective_user

    text = message.text.strip() if message.text else ""

    # ========== ADMIN SENDING MESSAGE ==========
    if user.id in ADMIN_IDS:
        active = context.bot_data["active_tickets"]
        target_telegram_id = active.get(user.id)
        if not target_telegram_id:
            await message.reply_text(
                "No active ticket. Use /clients to see users and /open <user_id> to start chatting."
            )
            return

        client_row = get_client_by_telegram_id(target_telegram_id)
        if client_row is None:
            await message.reply_text("That client is not known in the database.")
            return

        client_id = client_row["id"]

        try:
            msg_type, content = classify_message(message)

            if message.text:
                await context.bot.send_message(chat_id=target_telegram_id, text=text)
            else:
                await message.copy(chat_id=target_telegram_id)

            log_message(client_id, "from_admin", msg_type, content)
            await message.reply_text("✅ Sent to client.")
        except Exception as e:
            logger.exception("Failed to send admin message to client.")
            await message.reply_text(f"Error sending to client: {e}")
        return

    # ========== CLIENT SENDING MESSAGE ==========

    current_lang = context.user_data.get("lang")
    client_id = get_or_create_client(user.id, user.full_name, user.username, current_lang)

    if "lang" not in context.user_data:
        await send_language_prompt(update, context)
        return

    await message.reply_text(
        t(context, "auto_reply"),
        reply_markup=back_home_keyboard(context),
    )

    msg_type, content = classify_message(message)
    log_message(client_id, "from_client", msg_type, content)

    # Forward to ALL admins
    try:
        client_row = get_client_by_telegram_id(user.id)
        lang_code = client_row["lang"] or "unknown"
        last_choice = client_row["last_menu_choice"] or "None"

        N = 5
        recent_msgs = get_last_messages_for_summary(client_id, limit=N)

        lines = [
            "📩 New message from client (grouped):",
            f"ID       : {user.id}",
            f"Name     : {client_row['name'] or 'Unknown'}",
            f"Username : @{client_row['username'] or 'N/A'}",
            f"Language : {lang_code}",
            f"Last menu: {last_choice}",
            "",
            f"Conversation (last {len(recent_msgs)} message(s)):",
        ]

        for i, row in enumerate(recent_msgs, start=1):
            direction = row["direction"]
            msg_content = row["content"] or ""
            prefix = "[Client]" if direction == "from_client" else "[Admin]"
            lines.append(f"{i}) {prefix} {msg_content}")

        summary_text = "\n".join(lines)

        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(chat_id=admin_id, text=summary_text)
                if (
                    message.photo
                    or message.document
                    or message.video
                    or message.audio
                    or message.voice
                    or message.sticker
                ):
                    await message.copy(chat_id=admin_id)
            except Exception:
                logger.exception("Failed to forward client message to admin %s.", admin_id)

    except Exception:
        logger.exception("Failed to build or forward grouped client messages/media to admins.")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle button presses for:
    - language selection
    - main menu options
    - back to main menu
    """
    ensure_data_structures(context)
    query = update.callback_query
    data = query.data
    user = query.from_user

    await query.answer()

    # Admin inline handlers
    if user.id in ADMIN_IDS and data.startswith("admin_"):
        await handle_admin_inline(query, context)
        return

    # --- Language selection ---
    if data.startswith(LANG_CALLBACK_PREFIX):
        lang_code = data.split("_", 1)[1]
        if lang_code in TEXTS:
            context.user_data["lang"] = lang_code
            logger.info("User %s set language to %s", user.id, lang_code)

            update_client_lang(
                telegram_id=user.id,
                lang=lang_code,
                name=user.full_name,
                username=user.username,
            )

            client_row = get_client_by_telegram_id(user.id)

            # Notify all admins about language choice
            if user.id not in ADMIN_IDS:
                for admin_id in ADMIN_IDS:
                    try:
                        await context.bot.send_message(
                            chat_id=admin_id,
                            text=(
                                "🌐 *Client language selected:*\n"
                                f"- Name: {client_row['name'] or 'Unknown'}\n"
                                f"- ID: `{user.id}`\n"
                                f"- Username: @{client_row['username'] or 'N/A'}\n"
                                f"- Language code: `{lang_code}`"
                            ),
                            parse_mode="Markdown",
                        )
                    except Exception:
                        logger.exception("Failed to forward language selection to admin %s.", admin_id)

            await query.edit_message_text(
                TEXTS[lang_code]["start"],
                reply_markup=main_menu_keyboard(context),
                parse_mode="Markdown",
            )
        else:
            await query.edit_message_text("Unsupported language.")
        return

    if "lang" not in context.user_data:
        await query.edit_message_text(
            TEXTS[LANG_EN]["language_prompt"],
            reply_markup=language_keyboard(),
            parse_mode="Markdown",
        )
        return

    # --- Back to main menu ---
    if data == CALLBACK_GO_BACK:
        await query.edit_message_text(
            t(context, "start"),
            reply_markup=main_menu_keyboard(context),
            parse_mode="Markdown",
        )
        return

    # --- Main menu buttons -> service responses ---
    key_map = {
        CALLBACK_BOOK_MEETUP: "resp_book_meetup",
        CALLBACK_COURT_CASE: "resp_court_case",
        CALLBACK_LAND_CASE: "resp_land_case",
        CALLBACK_REGIS_CASE: "resp_regis_case",
        CALLBACK_REQ_CALL: "resp_req_call",
        CALLBACK_REQ_LOCA: "resp_req_loca",
    }
    key = key_map.get(data)

    if key:
        await query.edit_message_text(
            t(context, key),
            parse_mode="Markdown",
            reply_markup=back_button_keyboard(context),
        )

        # Notify all admins about menu selection
        try:
            lang_code = get_user_lang(context)
            get_or_create_client(user.id, user.full_name, user.username, lang_code)
            client_row = get_client_by_telegram_id(user.id)
            previous_label = client_row["last_menu_choice"]

            btn_labels = {
                CALLBACK_BOOK_MEETUP: TEXTS[lang_code]["btn_book_meetup"],
                CALLBACK_COURT_CASE: TEXTS[lang_code]["btn_court_case"],
                CALLBACK_LAND_CASE: TEXTS[lang_code]["btn_land_case"],
                CALLBACK_REGIS_CASE: TEXTS[lang_code]["btn_regis_case"],
                CALLBACK_REQ_CALL: TEXTS[lang_code]["btn_req_call"],
                CALLBACK_REQ_LOCA: TEXTS[lang_code]["btn_req_loca"],
            }
            selected_label = btn_labels.get(data, data)
            update_client_last_menu_choice(user.id, selected_label)

            if user.id not in ADMIN_IDS:
                lines = [
                    "📋 *Client menu selection:*",
                    f"- Name: {client_row['name'] or 'Unknown'}",
                    f"- ID: `{user.id}`",
                    f"- Username: @{client_row['username'] or 'N/A'}",
                    f"- Language: {lang_code}",
                    f"- Selected: {selected_label}",
                ]
                if previous_label and previous_label != selected_label:
                    lines.append(f"- Previous selection: {previous_label}")

                notification = "\n".join(lines)
                for admin_id in ADMIN_IDS:
                    try:
                        await context.bot.send_message(
                            chat_id=admin_id,
                            text=notification,
                            parse_mode="Markdown",
                        )
                    except Exception:
                        logger.exception("Failed to forward menu selection to admin %s.", admin_id)
        except Exception:
            logger.exception("Failed to process menu selection notifications.")

    else:
        await query.edit_message_text(
            t(context, "start"),
            reply_markup=main_menu_keyboard(context),
            parse_mode="Markdown",
        )
