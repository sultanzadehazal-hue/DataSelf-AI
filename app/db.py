import sqlite3
import json
import uuid
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "dataself.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(messages)").fetchall()
        ]

        if "chat_id" not in columns:
            conn.execute("""
                ALTER TABLE messages
                ADD COLUMN chat_id TEXT
            """)

        conn.execute("""
            UPDATE messages
            SET chat_id = 'default'
            WHERE chat_id IS NULL
        """)

        conn.execute("""
            INSERT OR IGNORE INTO chats (id, title)
            VALUES ('default', 'Основной диалог')
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS financial_audit_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS latest_diagnostics (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                data TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS diagnostics_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                data TEXT NOT NULL,
                ai_analysis TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Добавляем поле analysis в существующую таблицу, не удаляя историю.
        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(diagnostics_history)"
            ).fetchall()
        ]

        if "analysis" not in columns:
            conn.execute("""
                ALTER TABLE diagnostics_history
                ADD COLUMN analysis TEXT
            """)


def create_chat(title="Новый диалог"):
    chat_id = str(uuid.uuid4())
    with connect() as conn:
        conn.execute(
            "INSERT INTO chats (id, title) VALUES (?, ?)",
            (chat_id, title)
        )
    return chat_id


def get_chats():
    with connect() as conn:
        rows = conn.execute("""
            SELECT id, title, created_at, updated_at
            FROM chats
            ORDER BY updated_at DESC
        """).fetchall()
    return [dict(row) for row in rows]


def get_chat(chat_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT id, title, created_at, updated_at
            FROM chats
            WHERE id = ?
        """, (chat_id,)).fetchone()
    return dict(row) if row else None


def update_chat_title(chat_id, title):
    with connect() as conn:
        cursor = conn.execute("""
            UPDATE chats
            SET title = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (title, chat_id))
    return cursor.rowcount > 0


def delete_chat(chat_id):
    if chat_id == "default":
        return False
    with connect() as conn:
        conn.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )
        cursor = conn.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )
    return cursor.rowcount > 0


def add_message(role, content, chat_id="default"):
    with connect() as conn:
        conn.execute("""
            INSERT INTO messages(role, content, chat_id)
            VALUES (?, ?, ?)
        """, (role, content, chat_id))
        conn.execute("""
            UPDATE chats
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (chat_id,))


def get_messages(limit=100, chat_id="default"):
    with connect() as conn:
        rows = conn.execute("""
            SELECT role, content, created_at
            FROM messages
            WHERE chat_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (chat_id, limit)).fetchall()
    return [dict(row) for row in reversed(rows)]


def clear_messages(chat_id="default"):
    with connect() as conn:
        conn.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )


def save_latest_diagnostics(diagnostics):
    data = json.dumps(diagnostics, ensure_ascii=False)
    with connect() as conn:
        conn.execute("""
            INSERT INTO latest_diagnostics (id, data)
            VALUES (1, ?)
            ON CONFLICT(id) DO UPDATE SET
                data = excluded.data,
                updated_at = CURRENT_TIMESTAMP
        """, (data,))


def get_latest_diagnostics():
    with connect() as conn:
        row = conn.execute("""
            SELECT data
            FROM latest_diagnostics
            WHERE id = 1
        """).fetchone()
    if row is None:
        return None
    return json.loads(row["data"])


def save_diagnostic(
    file_name,
    diagnostics,
    ai_analysis=None,
    analysis=None
):
    data = json.dumps(diagnostics, ensure_ascii=False)
    analysis_data = (
        json.dumps(analysis, ensure_ascii=False)
        if analysis is not None else None
    )

    with connect() as conn:
        cursor = conn.execute("""
            INSERT INTO diagnostics_history (
                file_name,
                data,
                ai_analysis,
                analysis
            )
            VALUES (?, ?, ?, ?)
        """, (file_name, data, ai_analysis, analysis_data))
        diagnostic_id = cursor.lastrowid

    save_latest_diagnostics(diagnostics)
    return diagnostic_id


def get_diagnostics_history(limit=100):
    with connect() as conn:
        rows = conn.execute("""
            SELECT
                id,
                file_name,
                created_at,
                ai_analysis
            FROM diagnostics_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()
    return [dict(row) for row in rows]


def get_diagnostic(diagnostic_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT *
            FROM diagnostics_history
            WHERE id = ?
        """, (diagnostic_id,)).fetchone()

    if row is None:
        return None

    result = dict(row)
    result["data"] = json.loads(result["data"])

    if result.get("analysis"):
        result["analysis"] = json.loads(result["analysis"])
    else:
        result["analysis"] = None

    return result


def save_financial_audit(file_name, result):
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO financial_audit_history (file_name, result) VALUES (?, ?)",
            (file_name, json.dumps(result, ensure_ascii=False))
        )
        return cursor.lastrowid


def get_financial_audit_history(limit=50):
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, file_name, created_at, result FROM financial_audit_history ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    output = []
    for row in rows:
        item = dict(row)
        result = json.loads(item.pop("result"))
        item["total_rows"] = result.get("total_rows", 0)
        item["findings_count"] = result.get("findings_count", 0)
        item["severity_counts"] = result.get("severity_counts", {})
        output.append(item)
    return output


def get_financial_audit(audit_id):
    with connect() as conn:
        row = conn.execute(
            "SELECT id, file_name, result, created_at FROM financial_audit_history WHERE id = ?",
            (audit_id,)
        ).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["result"] = json.loads(item["result"])
    return item
