# db.py
import json
import sqlite3
from datetime import datetime, timezone

DB_PATH = "vlex_bot.db"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db() -> None:
    """
    Create SQLite tables if they do not exist.
    Also runs migrations to add new columns to existing databases.
    """
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id      INTEGER UNIQUE NOT NULL,
                name             TEXT,
                username         TEXT,
                lang             TEXT,
                first_seen       TEXT,
                last_seen        TEXT,
                last_menu_choice TEXT,
                menu_choices     TEXT DEFAULT '[]',
                total_messages   INTEGER DEFAULT 0
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id  INTEGER NOT NULL,
                direction  TEXT NOT NULL,
                msg_type   TEXT NOT NULL,
                content    TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
            """
        )
        conn.commit()

        # ── Migrations: safely add new columns to existing databases ──
        existing = {row[1] for row in c.execute("PRAGMA table_info(clients)")}
        if "menu_choices" not in existing:
            c.execute("ALTER TABLE clients ADD COLUMN menu_choices TEXT DEFAULT '[]'")
        if "total_messages" not in existing:
            c.execute("ALTER TABLE clients ADD COLUMN total_messages INTEGER DEFAULT 0")
        conn.commit()


# ─────────────────────────────────────────────
#   CLIENT HELPERS
# ─────────────────────────────────────────────

def get_or_create_client(
    telegram_id: int, name: str | None, username: str | None, lang: str | None
) -> int:
    """
    Ensure a client row exists; update basic info; return client_id.
    """
    ts = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT id FROM clients WHERE telegram_id = ?", (telegram_id,))
        row = c.fetchone()
        if row:
            if lang is not None:
                c.execute(
                    """
                    UPDATE clients
                    SET name = ?, username = ?, lang = ?, last_seen = ?
                    WHERE telegram_id = ?
                    """,
                    (name, username, lang, ts, telegram_id),
                )
            else:
                c.execute(
                    """
                    UPDATE clients
                    SET name = ?, username = ?, last_seen = ?
                    WHERE telegram_id = ?
                    """,
                    (name, username, ts, telegram_id),
                )
            conn.commit()
            return row["id"]
        else:
            c.execute(
                """
                INSERT INTO clients
                    (telegram_id, name, username, lang, first_seen, last_seen,
                     menu_choices, total_messages)
                VALUES (?, ?, ?, ?, ?, ?, '[]', 0)
                """,
                (telegram_id, name, username, lang, ts, ts),
            )
            client_id = c.lastrowid
            conn.commit()
            return client_id


def get_client_by_telegram_id(telegram_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM clients WHERE telegram_id = ?", (telegram_id,))
        return c.fetchone()


def list_all_clients():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM clients ORDER BY last_seen DESC")
        return c.fetchall()


def update_client_lang(
    telegram_id: int, lang: str, name: str | None, username: str | None
) -> int:
    """
    Set client language, creating the client if needed. Returns client_id.
    """
    return get_or_create_client(telegram_id, name, username, lang)


# ─────────────────────────────────────────────
#   MENU CHOICE  (appends to history list)
# ─────────────────────────────────────────────

def update_client_last_menu_choice(telegram_id: int, choice: str) -> None:
    """
    • Overwrites last_menu_choice with the latest pick (unchanged behaviour).
    • Appends an entry to menu_choices (JSON array) so the full history is kept.
      Each entry: {"choice": "<label>", "at": "<iso timestamp>"}
    """
    ts = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute(
            "SELECT menu_choices FROM clients WHERE telegram_id = ?",
            (telegram_id,),
        )
        row = c.fetchone()
        if row is None:
            return

        try:
            history: list = json.loads(row["menu_choices"] or "[]")
        except (json.JSONDecodeError, TypeError):
            history = []

        history.append({"choice": choice, "at": ts})

        c.execute(
            """
            UPDATE clients
            SET last_menu_choice = ?,
                menu_choices     = ?,
                last_seen        = ?
            WHERE telegram_id = ?
            """,
            (choice, json.dumps(history, ensure_ascii=False), ts, telegram_id),
        )
        conn.commit()


def get_menu_choice_history(telegram_id: int) -> list:
    """
    Return the full menu-choice history for a client as a list of dicts:
    [{"choice": "...", "at": "..."}, ...]
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute(
            "SELECT menu_choices FROM clients WHERE telegram_id = ?",
            (telegram_id,),
        )
        row = c.fetchone()
        if row is None:
            return []
        try:
            return json.loads(row["menu_choices"] or "[]")
        except (json.JSONDecodeError, TypeError):
            return []


# ─────────────────────────────────────────────
#   MESSAGES
# ─────────────────────────────────────────────

def log_message(
    client_id: int, direction: str, msg_type: str, content: str
) -> None:
    """
    Insert a message row and increment the client's total_messages counter.
    Only client-originated messages (direction == 'from_client') are counted.
    """
    ts = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute(
            """
            INSERT INTO messages (client_id, direction, msg_type, content, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (client_id, direction, msg_type, content, ts),
        )
        if direction == "from_client":
            c.execute(
                """
                UPDATE clients
                SET total_messages = total_messages + 1,
                    last_seen      = ?
                WHERE id = ?
                """,
                (ts, client_id),
            )
        conn.commit()


def get_recent_messages(client_id: int, limit: int = 50):
    """
    Return messages in chronological order (oldest -> newest).
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute(
            """
            SELECT direction, msg_type, content, created_at
            FROM messages
            WHERE client_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (client_id, limit),
        )
        return c.fetchall()


def get_last_messages_for_summary(client_id: int, limit: int = 5):
    """
    Return last N messages in chronological order (for admin summaries).
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute(
            """
            SELECT direction, msg_type, content, created_at
            FROM messages
            WHERE client_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (client_id, limit),
        )
        rows = c.fetchall()
        return list(reversed(rows))
