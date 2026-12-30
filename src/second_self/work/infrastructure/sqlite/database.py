"""The database: everything Mnemosyne knows, in one local file.

Threads are not stored. They are worked out again from the turns and your corrections,
so a better tracker improves the past as well as the future.
"""

import sqlite3
from pathlib import Path

# Each step runs once, in order. Never change a step that was released: add a new one.
_STEPS = (
    """
    CREATE TABLE IF NOT EXISTS turns (
        id TEXT PRIMARY KEY, session TEXT NOT NULL, at REAL NOT NULL, project TEXT NOT NULL, branch TEXT NOT NULL,
        text TEXT NOT NULL, files TEXT NOT NULL, commits INTEGER NOT NULL, merged INTEGER NOT NULL,
        tests_failing INTEGER, reply TEXT NOT NULL, title TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS turns_at ON turns(at);
    CREATE TABLE IF NOT EXISTS corrections (turn TEXT PRIMARY KEY, thread TEXT NOT NULL, at REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS moves (old TEXT PRIMARY KEY, new TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS marks (
        thread TEXT PRIMARY KEY, name TEXT, pinned INTEGER NOT NULL DEFAULT 0, done_at REAL
    );
    """,
    """
    ALTER TABLE turns ADD COLUMN outcome TEXT NOT NULL DEFAULT '';
    ALTER TABLE turns ADD COLUMN changed TEXT;
    ALTER TABLE turns ADD COLUMN only_memory INTEGER NOT NULL DEFAULT 0;
    CREATE TABLE revisits (thread TEXT NOT NULL, at REAL NOT NULL);
    CREATE TABLE bookmarks (
        path TEXT PRIMARY KEY, size INTEGER NOT NULL, modified INTEGER NOT NULL, folder TEXT NOT NULL, reading TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE traits (id TEXT PRIMARY KEY, statement TEXT NOT NULL, confirmed INTEGER NOT NULL, rejected INTEGER NOT NULL);
    CREATE TABLE evidence (
        trait TEXT NOT NULL, message TEXT NOT NULL, session TEXT NOT NULL, at REAL NOT NULL, quote TEXT NOT NULL,
        PRIMARY KEY (trait, message)
    );
    """,
    "ALTER TABLE turns ADD COLUMN choices TEXT NOT NULL DEFAULT '[]'",
    """
    ALTER TABLE turns ADD COLUMN until REAL;
    CREATE TABLE save_points (project TEXT NOT NULL, at REAL NOT NULL);
    CREATE TABLE settled (message TEXT PRIMARY KEY);
    """,
)


def connect(path: Path, any_thread: bool = False) -> sqlite3.Connection:
    """With `any_thread`, the caller sees to it that only one thread uses it at a time."""
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=30, check_same_thread=not any_thread)  # several agents may be connected at once
    try:
        if _steps_done(connection) < len(_STEPS):
            _upgrade(connection)
    except BaseException:
        connection.close()
        raise
    return connection


def _upgrade(connection: sqlite3.Connection) -> None:
    connection.execute("BEGIN IMMEDIATE")
    with connection:
        # Only now that nobody else can upgrade it is it certain which steps are left.
        for step in _STEPS[_steps_done(connection) :]:
            for statement in step.split(";"):
                connection.execute(statement)
        connection.execute(f"PRAGMA user_version = {len(_STEPS)}")


def _steps_done(connection: sqlite3.Connection) -> int:
    done: int = connection.execute("PRAGMA user_version").fetchone()[0]
    return done
