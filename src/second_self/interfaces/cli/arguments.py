import argparse
from collections.abc import Sequence
from pathlib import Path

_ON_ONE_THREAD = {
    "show": "the messages in a thread",
    "pin": "keep a thread active",
    "unpin": "let it fade again",
    "done": "this work is finished",
}


class Arguments(argparse.Namespace):
    """What was typed. A command only has the values that belong to it."""

    source: Path | None
    command: str
    all: bool
    thread: str
    name: str
    message: str
    into: str
    old: str
    words: list[str]
    trait: str
    statement: str
    new: str
    port: int
    quietly: bool
    team_port: int


def parse_arguments(argv: Sequence[str] | None = None) -> Arguments:
    parser = argparse.ArgumentParser(prog="second-self", description="Mnemosyne, a memory of you and your work.")
    parser.add_argument("--source", type=Path, help="Claude Code history (default: ~/.claude/projects)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sync", help="read new history")
    commands.add_parser("now", help="what am I working on?")
    commands.add_parser("open", help="what did I leave open?")
    commands.add_parser("settled", help="this question needs no answer any more").add_argument("message")
    commands.add_parser("context", help="what an agent is told when it starts")
    commands.add_parser("search", help="find past work").add_argument("words", nargs="+")
    commands.add_parser("me", help="what is known about you, and why")
    for name, text in {"agree": "yes, this is true of me", "reject": "no, this is not true of me"}.items():
        commands.add_parser(name, help=text).add_argument("trait")
    correct = commands.add_parser("correct", help="say what is true of you instead")
    correct.add_argument("trait")
    correct.add_argument("statement")
    page = commands.add_parser("ui", help="see your memory and your agents in the browser")
    page.add_argument("--port", type=int, default=4747)
    page.add_argument("--no-browser", dest="quietly", action="store_true", help="do not open the browser")
    page.add_argument("--team-port", type=int, default=4748, help="where a group you start or join finds this computer")
    commands.add_parser("mcp", help="let agents ask this memory; they start this themselves")
    commands.add_parser("threads", help="list threads").add_argument("--all", action="store_true", help="with archive")
    for name, text in _ON_ONE_THREAD.items():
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
    return parser.parse_args(argv, namespace=Arguments())
