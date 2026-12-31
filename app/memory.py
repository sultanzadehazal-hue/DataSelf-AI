
from .db import connect


def save_memory(category, content):
    with connect() as conn:
        conn.execute(
            "INSERT INTO memories (category, content) VALUES (?, ?)",
            (category, content)
        )


def get_memories(category=None):
    with connect() as conn:
        if category:
            rows = conn.execute(
                "SELECT id, category, content, created_at FROM memories WHERE category = ? ORDER BY id DESC",
                (category,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, category, content, created_at FROM memories ORDER BY id DESC"
            ).fetchall()

    return [dict(row) for row in rows]


def delete_memory(memory_id):
    with connect() as conn:
        conn.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )
def update_memory(memory_id, new_content):
    with connect() as conn:
        conn.execute(
            "UPDATE memories SET content = ? WHERE id = ?",
            (new_content, memory_id)
        )
def search_memory(keyword):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, category, content, created_at
            FROM memories
            WHERE content LIKE ?
            ORDER BY id DESC
            """,
            (f"%{keyword}%",)
        ).fetchall()

    return [dict(row) for row in rows]