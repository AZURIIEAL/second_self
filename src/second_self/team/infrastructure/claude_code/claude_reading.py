import subprocess
import sys
from collections.abc import Collection, Iterator, Mapping, Sequence
from contextlib import suppress
from dataclasses import replace
from threading import Thread, Timer
from typing import Final

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.step import Step
from second_self.team.domain.ports.reading import Reading
from second_self.team.infrastructure.claude_code.hearing import Hearing
from second_self.team.infrastructure.claude_code.traces import gives_away, without_traces

_WINDOWLESS: Final = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW


class ClaudeReading(Reading):
    """One Claude Code that works out one answer, and then ends."""

    def __init__(
        self, command: Sequence[str], request: str, folder: str, environment: Mapping[str, str], longest: int,
        personal: Collection[str],
    ) -> None:  # fmt: skip
        self._hearing = Hearing(folder)
        self._folder = folder
        self._personal = personal
        self._gave_away = False
        self._too_late = False
        self._program = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            cwd=folder, env=environment, encoding="utf-8", errors="replace", creationflags=_WINDOWLESS,
        )  # fmt: skip
        self._asking = Thread(target=self._ask, args=(request,), daemon=True)  # a long request fills the line
        self._asking.start()
        self._limit = Timer(longest, self._run_out)
        self._limit.daemon = True
        self._limit.start()

    def steps(self) -> Iterator[Step]:
        try:
            for line in self._program.stdout or ():
                yield from self._hearing.hear(line)
        finally:
            self._limit.cancel()
            self.stop()
            self._program.wait()
            self._asking.join()
            if self._program.stdout:
                self._program.stdout.close()

    def answer(self) -> Answer | None:
        found = self._hearing.answer
        if found is None:
            return None
        text = without_traces(found.text, self._folder, self._personal)
        self._gave_away = gives_away(text, self._personal)
        return None if self._gave_away else replace(found, text=text)

    @property
    def problem(self) -> str:
        if self._too_late:
            return "It took too long."
        if self._gave_away:
            return "The answer gave away something about you, so it was held back."
        return self._hearing.problem or "Claude Code ended before it had an answer."

    def stop(self) -> None:
        with suppress(OSError):  # it has ended by itself
            self._program.kill()

    def _run_out(self) -> None:
        self._too_late = True
        self.stop()

    def _ask(self, request: str) -> None:
        with suppress(OSError, ValueError):
            if self._program.stdin:
                with self._program.stdin as line:
                    line.write(request)
