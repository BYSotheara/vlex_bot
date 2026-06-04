# i18n.py
import logging
from telegram.ext import ContextTypes

from constants import LANG_KH, LANG_EN
from texts import TEXTS

logger = logging.getLogger(__name__)


def get_user_lang(context: ContextTypes.DEFAULT_TYPE) -> str:
    """
    Get the user's chosen language, defaulting to Khmer if not set.
    """
    lang = context.user_data.get("lang")
    if lang in TEXTS:
        return lang
    return LANG_KH  # default language


def t(context: ContextTypes.DEFAULT_TYPE, key: str) -> str:
    """
    Translation helper: get the text for the given key in the user's language.
    Falls back to English, then to the key name itself.
    """
    lang = get_user_lang(context)
    lang_texts = TEXTS.get(lang, {})
    if key in lang_texts:
        return lang_texts[key]
    # Fallback to English
    en_texts = TEXTS.get(LANG_EN, {})
    return en_texts.get(key, key)
