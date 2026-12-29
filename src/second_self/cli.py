"""Commands: see what Mnemosyne thinks you are doing, and tell it when it is wrong."""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from . import heat
from .history import norm, read_turns
from .store import Store
from .threads import Thread, track

SHORT = 6


class Mind:
    """The current picture: threads, their heat, and your marks on them."""

    def __init__(self, store: Store):
        self.store = store
        turns = store.turns()
        tracker = track(turns, corrections=store.corrections())
        self.threads = list(tracker.threads.values())
        self.now = tracker.tick
        times = [t.at for t in turns]
        self.rhythm = heat.learn(self.threads, self.now, times)
        self.projects = heat.by_project(self.threads)
        self.project_rhythm = heat.learn(self.projects, self.now, times)
        # A correction can fold one thread into another. Names, pins and old ids then
        # follow the work to the thread it is in now.
        self.placed = tracker.placed
        self.marks: dict[str, dict] = {}
        for thread, mark in sorted(store.marks().items(), key=lambda m: m[0] in tracker.threads):
            self.marks[tracker.placed.get(thread, thread)] = mark

    def layer(self, thread: Thread) -> str:
        mark = self.marks.get(thread.id, {})
        return heat.layer(thread, self.now, self.rhythm, mark.get("pinned", False), mark.get("done_at"))

    def name(self, thread: Thread, width: int = 68) -> str:
        given = self.marks.get(thread.id, {}).get("name")
        first = thread.turns[0]
        # A long opening message describes the work better than "okay" or "/init".
        said = max((t.text for t in thread.turns[:3]), key=lambda s: min(len(s), 80))
        text = " ".join((given or first.title or said).split())
        return text if len(text) <= width else text[: width - 1] + "…"

    def find(self, prefix: str) -> Thread:
        exact = {t.id for t in self.threads if t.id.startswith(prefix.lower())}
        ids = exact or {now for turn, now in self.placed.items() if turn.startswith(prefix.lower())}
        found = [t for t in self.threads if t.id in ids]
        if len(found) != 1:
            raise SystemExit(f"{'No thread' if not found else 'More than one thread'} starts with '{prefix}'.")
        return found[0]

    def line(self, thread: Thread) -> str:
        warmth = 1.0 if self.marks.get(thread.id, {}).get("pinned") else heat.heat(thread, self.now, self.rhythm)
        notes = [f"{len(thread.turns)} msg"]
        if self.marks.get(thread.id, {}).get("pinned"):
            notes.append("pinned")
        if heat.loose_ends(thread):
            notes.append("uncommitted or failing")
        project = thread.project.rsplit("/", 1)[-1]
        return f"  {thread.id[:SHORT]}  {warmth:4.0%}  {project}: {self.name(thread)}  ({', '.join(notes)})"


def _sync(store: Store, source: Path) -> int:
    return store.save_turns(read_turns(source))


def _now(mind: Mind) -> None:
    move = heat.movement(mind.threads, mind.now, mind.rhythm)
    print(f"You are on: {mind.name(move.current)}  [{move.current.project.rsplit('/', 1)[-1]}]")
    if move.detour_from:
        print(f"Looks like a detour from: {mind.name(move.detour_from)}")
    if move.juggling:
        print("Juggling: " + " | ".join(mind.name(t, 40) for t in move.juggling))
    if move.drifting:
        print("Drifting away from: " + " | ".join(mind.name(t, 40) for t in move.drifting))
    warm = sorted(((heat.heat(p, mind.now, mind.project_rhythm), p) for p in mind.projects), key=lambda x: -x[0])
    print("\nProjects")
    print("\n".join(f"  {w:4.0%}  {p.id.rsplit('/', 1)[-1]}" for w, p in warm if w >= heat.UNLIKELY))
    layers: dict[str, list[Thread]] = {heat.ACTIVE: [], heat.RECENT: [], heat.ARCHIVE: []}
    for thread in sorted(mind.threads, key=lambda t: -heat.heat(t, mind.now, mind.rhythm)):
        layers[mind.layer(thread)].append(thread)
    for title in (heat.ACTIVE, heat.RECENT):
        print(f"\n{title.capitalize()}")
        print("\n".join(mind.line(t) for t in layers[title]) or "  nothing")
    print(f"\nArchive: {len(layers[heat.ARCHIVE])} threads (second-self threads --all)")


def _show(mind: Mind, thread: Thread) -> None:
    print(f"{mind.name(thread, 200)}\n{thread.project}  layer: {mind.layer(thread)}\n")
    for turn in thread.turns:
        text = " ".join(turn.text.split())
        print(f"  {turn.id[:SHORT]}  {datetime.fromtimestamp(turn.at):%d %b %H:%M}  {text[:110]}")


def _move(mind: Mind, prefix: str, target: str) -> None:
    turns = [t for thread in mind.threads for t in thread.turns if t.id.startswith(prefix.lower())]
    if len(turns) != 1:
        raise SystemExit(f"{'No message' if not turns else 'More than one message'} starts with '{prefix}'.")
    mind.store.correct([turns[0].id], turns[0].id if target == "new" else mind.find(target).id)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="second-self", description="Mnemosyne, a memory of you and your work.")
    parser.add_argument("--source", type=Path, default=Path.home() / ".claude" / "projects", help="Claude Code history")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sync", help="read new history")
    commands.add_parser("now", help="what am I working on?")
    commands.add_parser("threads", help="list threads").add_argument("--all", action="store_true", help="with archive")
    for name, text in {
        "show": "the messages in a thread",
        "pin": "keep a thread active",
        "unpin": "let it fade again",
        "done": "this work is finished",
    }.items():
        commands.add_parser(name, help=text).add_argument("thread")
    rename = commands.add_parser("rename", help="give a thread a name")
    rename.add_argument("thread")
    rename.add_argument("name")
    move = commands.add_parser("move", help="put one message in another thread")
    move.add_argument("message")
    move.add_argument("thread", help="a thread, or 'new'")
    moved = commands.add_parser("moved", help="a project folder was renamed or moved")
    moved.add_argument("old")
    moved.add_argument("new")
    merge = commands.add_parser("merge", help="these two threads are the same work")
    merge.add_argument("thread")
    merge.add_argument("into")
    return parser


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = _parser().parse_args(argv)
    store = Store()
    try:
        if args.command == "sync":
            print(f"{_sync(store, args.source)} new messages")
            return
        if args.command == "moved":
            store.moved(norm(args.old), norm(args.new))
            return
        mind = Mind(store)
        if not mind.threads:
            raise SystemExit("Nothing here yet. Run: second-self sync")
        if args.command == "now":
            _now(mind)
        elif args.command == "threads":
            for thread in sorted(mind.threads, key=lambda t: -t.ticks[-1]):
                if args.all or mind.layer(thread) != heat.ARCHIVE:
                    print(mind.line(thread))
        elif args.command == "show":
            _show(mind, mind.find(args.thread))
        elif args.command in ("pin", "unpin"):
            store.mark(mind.find(args.thread).id, pinned=args.command == "pin")
        elif args.command == "done":
            store.mark(mind.find(args.thread).id, done_at=time.time(), pinned=False)
        elif args.command == "rename":
            store.mark(mind.find(args.thread).id, name=args.name)
        elif args.command == "move":
            _move(mind, args.message, args.thread)
        elif args.command == "merge":
            store.correct([t.id for t in mind.find(args.thread).turns], mind.find(args.into).id)
    finally:
        store.close()


if __name__ == "__main__":
    main()
