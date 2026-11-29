import os
import sqlite3
from datetime import datetime

DB_PATH = os.environ.get("DB_PATH", "meldingen.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meldingen (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                lat REAL NOT NULL,
                lng REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'nieuw',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def now():
    return datetime.now().isoformat(timespec="seconds")


def create(category, description, lat, lng):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO meldingen (category, description, lat, lng, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (category, description, lat, lng, now(), now()),
        )
        new_id = cur.lastrowid

    # pas na het "with"-blok is de insert echt opgeslagen (commit)
    return get(new_id)


def get(melding_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM meldingen WHERE id = ?", (melding_id,)).fetchone()
    return dict(row) if row else None


def list_all(status=None):
    sql = "SELECT * FROM meldingen"
    params = ()
    if status:
        sql += " WHERE status = ?"
        params = (status,)
    sql += " ORDER BY created_at DESC"

    with connect() as conn:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


def update_status(melding_id, status):
    with connect() as conn:
        conn.execute(
            "UPDATE meldingen SET status = ?, updated_at = ? WHERE id = ?",
            (status, now(), melding_id),
        )
    return get(melding_id)
