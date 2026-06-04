# constants.py

# ============ USER CALLBACKS ============

# Callback data constants (for user buttons)
CALLBACK_BOOK_MEETUP = "book_meetup"
CALLBACK_COURT_CASE = "court_case"
CALLBACK_LAND_CASE = "land_case"
CALLBACK_REGIS_CASE = "regis_case"
CALLBACK_REQ_CALL = "req_call"
CALLBACK_REQ_LOCA = "req_loca"
CALLBACK_GO_BACK = "go_back"

# ============ ADMIN CALLBACKS ============

# Main admin menu (used for "back to admin menu" button)
CALLBACK_ADMIN_MENU = "admin_menu"

# Admin panel actions
CALLBACK_ADMIN_LIST_CLIENTS = "admin_list_clients"
CALLBACK_ADMIN_CHOOSE_OPEN = "admin_choose_open"
CALLBACK_ADMIN_CLOSE_TICKET = "admin_close_ticket"
CALLBACK_ADMIN_CHOOSE_HISTORY = "admin_choose_history"

# These prefixes will be followed by the user_id (e.g. "admin_open_123456")
CALLBACK_ADMIN_OPEN_PREFIX = "admin_open_"
CALLBACK_ADMIN_HISTORY_PREFIX = "admin_history_"

# ============ LANGUAGES ============

# Language codes
LANG_KH = "km"
LANG_EN = "en"
LANG_ZH = "zh"

# Prefix for language callback data
LANG_CALLBACK_PREFIX = "lang_"
