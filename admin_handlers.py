# admin_handlers.py
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config import ADMIN_IDS
from constants import (
    CALLBACK_ADMIN_MENU,
    CALLBACK_ADMIN_LIST_CLIENTS,
    CALLBACK_ADMIN_CHOOSE_OPEN,
    CALLBACK_ADMIN_CLOSE_TICKET,
    CALLBACK_ADMIN_CHOOSE_HISTORY,
    CALLBACK_ADMIN_OPEN_PREFIX,
    CALLBACK_ADMIN_HISTORY_PREFIX,
)
from db import list_all_clients, get_client_by_telegram_id, get_recent_messages
from keyboards import admin_menu_keyboard
from utils import ensure_data_structures

logger = logging.getLogger(__name__)


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /admin – show admin inline menu (admin only).
    """
    user = update.effective_user
    if user.id not in ADMIN_IDS:
        await update.message.reply_text("This command is for admin only.")
        return

    await update.message.reply_text(
        "🔧 Admin panel:",
        reply_markup=admin_menu_keyboard(),
    )


async def list_clients_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /clients – admin only: nicely formatted list of all known clients.
    """
    ensure_data_structures(context)
    user = update.effective_user
    if user.id not in ADMIN_IDS:
        await update.message.reply_text("This command is for admin only.")
        return

    rows = list_all_clients()

    if not rows:
        await update.message.reply_text("No clients have contacted the bot yet.")
        return

    lines = ["👥 Clients who have contacted the bot:\n"]
    for i, row in enumerate(rows, start=1):
        uid = row["telegram_id"]
        name = row["name"] or "Unknown"
        username = row["username"] or "N/A"
        lang = row["lang"] or "n/a"
        last_choice = row["last_menu_choice"] or "None"

        lines.append(
            f"{i}) ID: {uid}\n"
            f"   Name    : {name}\n"
            f"   Username: @{username if username != 'N/A' else 'N/A'}\n"
            f"   Language: {lang}\n"
            f"   Last menu choice: {last_choice}\n"
        )

    await update.message.reply_text("\n".join(lines))


async def open_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /open <user_id> – start routing this admin's messages to that client.
    """
    ensure_data_structures(context)
    user = update.effective_user
    if user.id not in ADMIN_IDS:
        await update.message.reply_text("This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /open <user_id>")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("User ID must be a number. Example: /open 123456789")
        return

    client_row = get_client_by_telegram_id(target_id)
    if client_row is None:
        await update.message.reply_text("I don't recognize that user_id yet. They must message the bot first.")
        return

    context.bot_data["active_tickets"][user.id] = target_id
    name = client_row["name"] or "Unknown"
    await update.message.reply_text(
        f"✅ Ticket opened with: {name} (ID: `{target_id}`)",
        parse_mode="Markdown",
    )


async def close_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /close – stop routing this admin's messages to any client.
    """
    ensure_data_structures(context)
    user = update.effective_user
    if user.id not in ADMIN_IDS:
        await update.message.reply_text("This command is for admin only.")
        return

    active = context.bot_data["active_tickets"]
    if user.id in active:
        target_id = active.pop(user.id)
        await update.message.reply_text(
            f"🔚 Ticket closed for user ID: `{target_id}`",
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text("There is no open ticket at the moment.")


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /history <user_id> – admin only.
    Show the stored conversation history for a specific client.
    """
    ensure_data_structures(context)
    user = update.effective_user

    if user.id not in ADMIN_IDS:
        await update.message.reply_text("This command is for admin only.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /history <user_id>")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("User ID must be a number. Example: /history 123456789")
        return

    client_row = get_client_by_telegram_id(target_id)
    if client_row is None:
        await update.message.reply_text("I don't recognize that user_id. They must message the bot first.")
        return

    client_id = client_row["id"]
    msgs = get_recent_messages(client_id, limit=50)

    if not msgs:
        await update.message.reply_text("No stored conversation history for this user yet.")
        return

    name = client_row["name"] or "Unknown"
    username = client_row["username"] or "N/A"
    lang = client_row["lang"] or "n/a"
    last_choice = client_row["last_menu_choice"] or "None"

    lines = [
        "🗂 Conversation history:",
        f"ID       : {target_id}",
        f"Name     : {name}",
        f"Username : @{username if username != 'N/A' else 'N/A'}",
        f"Language : {lang}",
        f"Last menu: {last_choice}",
        "",
        f"Messages (last {len(msgs)}):",
    ]

    for i, row in enumerate(msgs, start=1):
        direction = row["direction"]
        content = row["content"] or ""
        prefix = "[Client]" if direction == "from_client" else "[Admin]"
        lines.append(f"{i}) {prefix} {content}")

    await update.message.reply_text("\n".join(lines))


async def handle_admin_inline(query, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle admin-only inline buttons.
    """
    ensure_data_structures(context)
    data = query.data
    user = query.from_user

    if user.id not in ADMIN_IDS:
        await query.answer("Admin only.", show_alert=True)
        return

    active_tickets = context.bot_data.get("active_tickets", {})

    # 1) Back to main admin menu
    if data == CALLBACK_ADMIN_MENU:
        await query.edit_message_text(
            "🔧 Admin panel:",
            reply_markup=admin_menu_keyboard(),
        )
        return

    # 2) List clients
    if data == CALLBACK_ADMIN_LIST_CLIENTS:
        rows = list_all_clients()
        if not rows:
            await query.edit_message_text(
                "No clients have contacted the bot yet.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        lines = ["👥 Clients who have contacted the bot:\n"]
        for i, row in enumerate(rows, start=1):
            uid = row["telegram_id"]
            name = row["name"] or "Unknown"
            username = row["username"] or "N/A"
            lang = row["lang"] or "n/a"
            last_choice = row["last_menu_choice"] or "None"

            lines.append(
                f"{i}) ID: {uid}\n"
                f"   Name    : {name}\n"
                f"   Username: @{username if username != 'N/A' else 'N/A'}\n"
                f"   Language: {lang}\n"
                f"   Last menu choice: {last_choice}\n"
            )

        await query.edit_message_text(
            "\n".join(lines),
            reply_markup=admin_menu_keyboard(),
        )
        return

    # 3) Choose client to open ticket
    if data == CALLBACK_ADMIN_CHOOSE_OPEN:
        rows = list_all_clients()
        if not rows:
            await query.edit_message_text(
                "No clients have contacted the bot yet.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        buttons = []
        for row in rows:
            uid = row["telegram_id"]
            name = row["name"] or "Unknown"
            label = f"{name} ({uid})"
            buttons.append([
                InlineKeyboardButton(label, callback_data=f"{CALLBACK_ADMIN_OPEN_PREFIX}{uid}")
            ])

        buttons.append([
            InlineKeyboardButton("⬅️ Back to admin menu", callback_data=CALLBACK_ADMIN_MENU)
        ])

        await query.edit_message_text(
            "Select a client to open a ticket with:",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return

    # 4) Actually open ticket for a given client
    if data.startswith(CALLBACK_ADMIN_OPEN_PREFIX):
        target_str = data[len(CALLBACK_ADMIN_OPEN_PREFIX):]
        try:
            target_id = int(target_str)
        except ValueError:
            await query.answer("Invalid user ID.", show_alert=True)
            return

        client_row = get_client_by_telegram_id(target_id)
        if client_row is None:
            await query.edit_message_text(
                "I don't recognize that user_id yet. They must message the bot first.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        active_tickets[user.id] = target_id
        name = client_row["name"] or "Unknown"

        await query.edit_message_text(
            f"✅ Ticket opened with: {name} (ID: {target_id})",
            reply_markup=admin_menu_keyboard(),
        )
        return

    # 5) Close ticket
    if data == CALLBACK_ADMIN_CLOSE_TICKET:
        if user.id in active_tickets:
            target_id = active_tickets.pop(user.id)
            await query.edit_message_text(
                f"🔚 Ticket closed for user ID: {target_id}",
                reply_markup=admin_menu_keyboard(),
            )
        else:
            await query.edit_message_text(
                "There is no open ticket at the moment.",
                reply_markup=admin_menu_keyboard(),
            )
        return

    # 6) Choose client to show history
    if data == CALLBACK_ADMIN_CHOOSE_HISTORY:
        rows = list_all_clients()
        if not rows:
            await query.edit_message_text(
                "No clients have contacted the bot yet.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        buttons = []
        for row in rows:
            uid = row["telegram_id"]
            name = row["name"] or "Unknown"
            label = f"{name} ({uid})"
            buttons.append([
                InlineKeyboardButton(label, callback_data=f"{CALLBACK_ADMIN_HISTORY_PREFIX}{uid}")
            ])

        buttons.append([
            InlineKeyboardButton("⬅️ Back to admin menu", callback_data=CALLBACK_ADMIN_MENU)
        ])

        await query.edit_message_text(
            "Select a client to view conversation history:",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return

    # 7) Show history for specific client
    if data.startswith(CALLBACK_ADMIN_HISTORY_PREFIX):
        target_str = data[len(CALLBACK_ADMIN_HISTORY_PREFIX):]
        try:
            target_id = int(target_str)
        except ValueError:
            await query.answer("Invalid user ID.", show_alert=True)
            return

        client_row = get_client_by_telegram_id(target_id)
        if client_row is None:
            await query.edit_message_text(
                "I don't recognize that user_id. They must message the bot first.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        client_id = client_row["id"]
        msgs = get_recent_messages(client_id, limit=50)

        if not msgs:
            await query.edit_message_text(
                "No stored conversation history for this user yet.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        name = client_row["name"] or "Unknown"
        username = client_row["username"] or "N/A"
        lang = client_row["lang"] or "n/a"
        last_choice = client_row["last_menu_choice"] or "None"

        lines = [
            "🗂 Conversation history:",
            f"ID       : {target_id}",
            f"Name     : {name}",
            f"Username : @{username if username != 'N/A' else 'N/A'}",
            f"Language : {lang}",
            f"Last menu: {last_choice}",
            "",
            f"Messages (last {len(msgs)}):",
        ]

        for i, row in enumerate(msgs, start=1):
            direction = row["direction"]
            content = row["content"] or ""
            prefix = "[Client]" if direction == "from_client" else "[Admin]"
            lines.append(f"{i}) {prefix} {content}")

        text = "\n".join(lines)
        if len(text) > 4000:
            text = text[:4000] + "\n\n(truncated...)"

        await query.edit_message_text(
            text,
            reply_markup=admin_menu_keyboard(),
        )
        return
