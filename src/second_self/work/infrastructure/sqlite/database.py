"""The database: everything Mnemosyne knows, in one local file.

Threads are not stored. They are worked out again from the turns and your corrections,
so a better tracker improves the past as well as the future.
"""

import sqlite3
from pathlib import Path

_SCHEMA = """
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
"""


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.executescript(_SCHEMA)
    return connection
