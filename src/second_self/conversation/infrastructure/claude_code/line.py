import subprocess
import sys
from collections.abc import Mapping, Sequence
from contextlib import suppress
from threading import Lock, Thread
from typing import Final

from second_self.conversation.domain.models.ids import RequestId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.ports.line import Line
from second_self.conversation.domain.ports.listener import Listener
from second_self.conversation.infrastructure.claude_code.wire import Wire

_PATIENCE: Final = 10  # seconds to end by itself
_WINDOWLESS: Final = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW


class ClaudeCodeLine(Line):
    """A Claude Code that runs for one chat. It ends when its line is closed, or when this program ends."""

    def __init__(self, command: Sequence[str], folder: str, environment: Mapping[str, str], listener: Listener) -> None:
        self._listener = listener
        self._wire = Wire(listener)
        self._sending = Lock()
        self._program = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=folder, env=environment, encoding="utf-8", errors="replace", creationflags=_WINDOWLESS,
        )  # fmt: skip
        self._complaints: list[str] = []
        self._readers = [Thread(target=read, daemon=True) for read in (self._read_complaints, self._read)]
        for reader in self._readers:
            reader.start()

    def say(self, text: str) -> None:
        self._send(self._wire.say(text))

    def stop(self) -> None:
        self._send(self._wire.stop())

    def switch(self, mode: Mode) -> None:
        self._send(self._wire.switch(mode))

    def allow(self, id: RequestId, answers: Mapping[str, str], remember: bool) -> None:
        self._send(self._wire.allow(id, answers, remember))

    def refuse(self, id: RequestId, why: str) -> None:
        self._send(self._wire.refuse(id, why))

    def close(self) -> None:
        with self._sending, suppress(OSError):
            if self._program.stdin:
                self._program.stdin.close()
        try:
            self._program.wait(_PATIENCE)
        except subprocess.TimeoutExpired:
            self._program.kill()
            self._program.wait()
        for reader in self._readers:
            reader.join(_PATIENCE)

    def _send(self, line: str) -> None:
        # When it is gone, the reader finds out and tells the listener why.
        with self._sending, suppress(OSError, ValueError):
            if self._program.stdin:
                self._program.stdin.write(line)
                self._program.stdin.flush()

    def _read(self) -> None:
        if self._program.stdout:
            with self._program.stdout as lines:
                for line in lines:
                    if reply := self._wire.hear(line):
                        self._send(reply)
        self._program.wait()
        self._readers[0].join(_PATIENCE)
        self._listener.hung_up(self._complaints[-1] if self._complaints else "Claude Code has ended.")

    def _read_complaints(self) -> None:
        if self._program.stderr:
            with self._program.stderr as lines:
                for line in lines:
                    if line.strip():
                        self._complaints = [line.strip()[:500]]
