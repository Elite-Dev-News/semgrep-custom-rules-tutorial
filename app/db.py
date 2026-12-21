import logging
import sqlite3

from flask import Flask, current_app, g

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    id INTEGER PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    url TEXT NOT NULL,
    owner TEXT NOT NULL,
    tag TEXT NOT NULL,
    clicks INTEGER NOT NULL DEFAULT 0
)
"""

SEED = [
    ("py1", "https://docs.python.org/3/", "demo", "python"),
    ("fl1", "https://flask.palletsprojects.com/", "demo", "python"),
    ("sg1", "https://semgrep.dev/docs/", "demo", "security"),
    ("hr1", "https://example.com/hr/salaries-2026", "bob", "private"),
    ("bk1", "https://example.com/bank/statement", "bob", "private"),
    ("ad1", "https://example.com/admin/keys", "alice", "private"),
]


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    with sqlite3.connect(app.config["DATABASE"]) as conn:
        conn.execute(SCHEMA)
        conn.executemany(
            "INSERT OR IGNORE INTO links (code, url, owner, tag) VALUES (?, ?, ?, ?)",
            SEED,
        )
    logger.info("database ready: %s", app.config["DATABASE"])
