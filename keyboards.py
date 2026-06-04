# keyboards.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from constants import (
    CALLBACK_BOOK_MEETUP,
    CALLBACK_COURT_CASE,
    CALLBACK_LAND_CASE,
    CALLBACK_REGIS_CASE,
    CALLBACK_REQ_CALL,
    CALLBACK_REQ_LOCA,
    CALLBACK_GO_BACK,
    LANG_KH,
    LANG_EN,
    LANG_ZH,
    LANG_CALLBACK_PREFIX,
    CALLBACK_ADMIN_MENU,
    CALLBACK_ADMIN_LIST_CLIENTS,
    CALLBACK_ADMIN_CHOOSE_OPEN,
    CALLBACK_ADMIN_CLOSE_TICKET,
    CALLBACK_ADMIN_CHOOSE_HISTORY,
)
from texts import LANGUAGES, TEXTS
from i18n import get_user_lang


def language_keyboard() -> InlineKeyboardMarkup:
    """
    Keyboard for language selection (shown on first contact).
    """
    buttons = [
        InlineKeyboardButton(
            f"{LANGUAGES[LANG_KH]['flag']} {LANGUAGES[LANG_KH]['label']}",
            callback_data=f"{LANG_CALLBACK_PREFIX}{LANG_KH}",
        ),
        InlineKeyboardButton(
            f"{LANGUAGES[LANG_EN]['flag']} {LANGUAGES[LANG_EN]['label']}",
            callback_data=f"{LANG_CALLBACK_PREFIX}{LANG_EN}",
        ),
        InlineKeyboardButton(
            f"{LANGUAGES[LANG_ZH]['flag']} {LANGUAGES[LANG_ZH]['label']}",
            callback_data=f"{LANG_CALLBACK_PREFIX}{LANG_ZH}",
        ),
    ]
    # One button per row
    return InlineKeyboardMarkup([[b] for b in buttons])


def main_menu_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    """
    Main menu keyboard for the user.
    """
    lang = get_user_lang(context)
    texts = TEXTS[lang]
    keyboard = [
        [InlineKeyboardButton(texts["btn_book_meetup"], callback_data=CALLBACK_BOOK_MEETUP)],
        [InlineKeyboardButton(texts["btn_court_case"], callback_data=CALLBACK_COURT_CASE)],
        [InlineKeyboardButton(texts["btn_land_case"], callback_data=CALLBACK_LAND_CASE)],
        [InlineKeyboardButton(texts["btn_regis_case"], callback_data=CALLBACK_REGIS_CASE)],
        [InlineKeyboardButton(texts["btn_req_call"], callback_data=CALLBACK_REQ_CALL)],
        [InlineKeyboardButton(texts["btn_req_loca"], callback_data=CALLBACK_REQ_LOCA)],
    ]
    return InlineKeyboardMarkup(keyboard)


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Inline keyboard for admin panel.
    """
    keyboard = [
        [InlineKeyboardButton("📋 List Clients", callback_data=CALLBACK_ADMIN_LIST_CLIENTS)],
        [InlineKeyboardButton("📂 Open Ticket", callback_data=CALLBACK_ADMIN_CHOOSE_OPEN)],
        [InlineKeyboardButton("❌ Close Ticket", callback_data=CALLBACK_ADMIN_CLOSE_TICKET)],
        [InlineKeyboardButton("🗂 Show History", callback_data=CALLBACK_ADMIN_CHOOSE_HISTORY)],
    ]
    return InlineKeyboardMarkup(keyboard)


def back_button_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    lang = get_user_lang(context)
    text = TEXTS[lang]["btn_back"]
    keyboard = [[InlineKeyboardButton(text, callback_data=CALLBACK_GO_BACK)]]
    return InlineKeyboardMarkup(keyboard)


def back_home_keyboard(context: ContextTypes.DEFAULT_TYPE) -> InlineKeyboardMarkup:
    lang = get_user_lang(context)
    text = TEXTS[lang]["btn_home"]
    keyboard = [[InlineKeyboardButton(text, callback_data=CALLBACK_GO_BACK)]]
    return InlineKeyboardMarkup(keyboard)
