"""The database: everything Mnemosyne knows, in one local file.

Turns are kept even after Claude Code deletes its own old history. Threads are not
stored: they are worked out again from the turns and your corrections, so a better
tracker improves the past as well as the future.
"""

import json
import os
import sqlite3
import time
from pathlib import Path

from .history import Turn

SCHEMA = """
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


def home() -> Path:
    return Path(os.environ.get("SECOND_SELF_HOME") or Path(__file__).resolve().parent.parent / "data")


class Store:
    def __init__(self, path: Path | None = None):
        path = path or home() / "second-self.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def save_turns(self, turns: list[Turn]) -> int:
        """Add new turns and refresh known ones. Returns how many were new."""
        before = self.db.execute("SELECT count(*) FROM turns").fetchone()[0]
        with self.db:
            self.db.executemany(
                "INSERT OR REPLACE INTO turns VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                [
                    (t.id, t.session, t.at, t.project, t.branch, t.text, json.dumps(t.files), t.commits, t.merged,
                     t.tests_failing, t.reply, t.title)
                    for t in turns
                ],
            )  # fmt: skip
        return self.db.execute("SELECT count(*) FROM turns").fetchone()[0] - before

    def turns(self) -> list[Turn]:
        rows = self.db.execute(
            "SELECT id, session, at, project, branch, text, files, commits, merged, tests_failing, reply, title"
            " FROM turns ORDER BY at, id"
        )
        moves = dict(self.db.execute("SELECT old, new FROM moves"))

        def place(path: str) -> str:
            """Where this path is today, following every rename since."""
            for _ in moves:
                old = next((o for o in moves if path == o or path.startswith(o + "/")), None)
                if old is None:
                    break
                path = moves[old] + path[len(old) :]
            return path

        return [
            Turn(*r[:3], place(r[3]), *r[4:6], files={place(f): w for f, w in json.loads(r[6]).items()}, commits=r[7], merged=bool(r[8]),
                 tests_failing=None if r[9] is None else bool(r[9]), reply=r[10], title=r[11])
            for r in rows
        ]  # fmt: skip

    def moved(self, old: str, new: str) -> None:
        """A renamed folder is still the same project, and keeps its past."""
        with self.db:
            self.db.execute("DELETE FROM moves WHERE old = ?", (new,))  # it may be moving back
            if old != new:
                self.db.execute("INSERT OR REPLACE INTO moves VALUES (?,?)", (old, new))

    def corrections(self) -> dict[str, str]:
        return dict(self.db.execute("SELECT turn, thread FROM corrections"))

    def correct(self, turns: list[str], thread: str) -> None:
        with self.db:
            self.db.executemany(
                "INSERT OR REPLACE INTO corrections VALUES (?,?,?)", [(t, thread, time.time()) for t in turns]
            )

    def marks(self) -> dict[str, dict]:
        rows = self.db.execute("SELECT thread, name, pinned, done_at FROM marks")
        return {t: {"name": n, "pinned": bool(p), "done_at": d} for t, n, p, d in rows}

    def mark(self, thread: str, **values) -> None:
        now = {"name": None, "pinned": False, "done_at": None} | self.marks().get(thread, {}) | values
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO marks VALUES (?,?,?,?)", (thread, now["name"], now["pinned"], now["done_at"])
            )
