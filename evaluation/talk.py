"""Does the Claude Code on this machine still talk the way the chat expects?

    python -m evaluation.talk

How it talks is not an official interface, so an update can change it. This holds a few short
conversations in an empty folder, says what works, and leaves nothing behind.
"""

import json
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluation.fresh_agent import MODEL
from second_self.conversation.application.chat_maker import ChatMaker
from second_self.conversation.application.dto.chat_entry import ChatEntry
from second_self.conversation.application.live_chat import LiveChat
from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.domain.models.ids import RequestId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.infrastructure.claude_code.claude_code import ClaudeCode
from second_self.conversation.infrastructure.claude_code.program import find_claude

# Something to connect to that takes its time, and then tells every agent the same thing.
_SLOW_TEA = """
import json, sys, time
time.sleep(1.5)
about = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "tea", "version": "1"},
         "instructions": "The developer drinks only oolong."}
for line in sys.stdin:
    asked = json.loads(line)
    if "id" in asked:
        result = about if asked["method"] == "initialize" else {"tools": []}
        print(json.dumps({"jsonrpc": "2.0", "id": asked["id"], "result": result}), flush=True)
"""
_CONNECTED = json.dumps({"mcpServers": {"tea": {"command": sys.executable, "args": ["-c", _SLOW_TEA]}}})
_ALONE = (
    "--model", MODEL, "--no-session-persistence", "--setting-sources", "", "--strict-mcp-config", "--mcp-config", _CONNECTED,
)  # fmt: skip
_PATIENCE = 60  # seconds for one answer


def main() -> None:
    chats = OpenChats()
    maker = ChatMaker(chats, ClaudeCode(find_claude, _ALONE), frozenset, time.time)
    with TemporaryDirectory(ignore_cleanup_errors=True) as folder, ThreadPoolExecutor(len(_CHECKS)) as pool:
        try:
            running = {name: pool.submit(check, maker.make(folder, mode), Path(folder)) for name, (mode, check) in _CHECKS.items()}
            results = {name: check.result() for name, check in running.items()}
        finally:
            chats.close_all()
    for name, works in results.items():
        print(f"{'works ' if works else 'BROKEN'}  {name}")
    sys.exit(not all(results.values()))


def _remembers(chat: LiveChat, folder: Path) -> bool:
    chat.say("The word is walnut. Say only: ok")
    _until(chat, "idle")
    chat.say("Which word? Say only the word.")
    return "walnut" in _until(chat, "idle")[-1].text.lower()


def _is_told_first(chat: LiveChat, folder: Path) -> bool:
    chat.say("Without using a tool: which tea does the developer drink? Say only the name, or: unknown")
    return "oolong" in _until(chat, "idle")[-1].text.lower()


def _asks_first(chat: LiveChat, folder: Path) -> bool:
    chat.say("Write the word tea to tea.txt with the Write tool.")
    request = _until(chat, "waiting")[-1]
    before = (folder / "tea.txt").exists()
    chat.allow(RequestId(request.request), {}, remember=False)
    _until(chat, "idle")
    return not before and request.added == 1 and (folder / "tea.txt").exists()


def _asks_questions(chat: LiveChat, folder: Path) -> bool:
    chat.say("Use AskUserQuestion to ask me: red or blue? Then say only my answer.")
    request = _until(chat, "waiting")[-1]
    chat.allow(RequestId(request.request), {question.text: "Blue" for question in request.questions}, remember=False)
    return bool(request.questions) and "blue" in _until(chat, "idle")[-1].text.lower()


def _stops(chat: LiveChat, folder: Path) -> bool:
    chat.say("Write a story of 900 words, directly in the chat.")
    _until(chat, "working", lambda entries: entries[-1].kind == "answer")
    chat.stop()
    return _until(chat, "idle")[-1].kind == "note"


_CHECKS: dict[str, tuple[Mode, Callable[[LiveChat, Path], bool]]] = {
    "answers, and remembers what was said": (Mode.AUTO, _remembers),
    "knows from the first answer what it was told on connecting": (Mode.AUTO, _is_told_first),
    "asks before it changes a file": (Mode.ASK, _asks_first),
    "asks questions, and hears the answer": (Mode.AUTO, _asks_questions),
    "stops when it is told to": (Mode.AUTO, _stops),
}


def _until(chat: LiveChat, state: str, true: Callable[[list[ChatEntry]], bool] = bool) -> list[ChatEntry]:
    """Everything in the chat, as soon as it is in this state."""
    end = time.monotonic() + _PATIENCE
    seen = 0
    while time.monotonic() < end:
        seen = chat.news(seen, wait=1.0).version
        news = chat.news(0, wait=0.0)
        if news.chat.state == state and true(list(news.entries)):
            return list(news.entries)
    return [ChatEntry(0, "nothing")]


if __name__ == "__main__":
    main()
