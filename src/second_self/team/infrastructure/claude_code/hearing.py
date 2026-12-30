"""Understand what Claude Code says while it works out an answer: one line of JSON for everything that happens."""

import json
import os
import re
from typing import Final

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.step import Step
from second_self.team.infrastructure.raw import Raw, items, mapping, number, text, texts

_LIMIT: Final = re.compile(r"limit|quota|overloaded", re.I)
_LOGIN: Final = re.compile(r"log ?in|auth|credential|api key", re.I)


class Hearing:
    def __init__(self, folder: str) -> None:
        self._folder = folder
        self._begun: dict[str, Step] = {}  # what is looked at, by the id of the call
        self.answer: Answer | None = None
        self.problem = ""

    def hear(self, line: str) -> list[Step]:
        try:
            said = mapping(json.loads(line))
        except ValueError:
            return []
        match said.get("type"):
            case "assistant":
                return [step for part in _parts(said) if part.get("type") == "tool_use" and (step := self._begins(part))]
            case "user":
                return [step for part in _parts(said) if part.get("type") == "tool_result" and (step := self._ends(part))]
            case "result":
                self._concludes(said)
        return []

    def _begins(self, call: Raw) -> Step | None:
        given = mapping(call.get("input"))
        match text(call.get("name")):
            case "Read":
                file = self._inside(text(given.get("file_path")))
                step = Step(f"Reading {file}", file) if file else Step("Trying to read outside the project")
            case "Grep":
                step = Step(f"Searching the code for {text(given.get('pattern'))[:80]}")
            case "Glob":
                step = Step("Looking through the files")
            case "StructuredOutput":
                step = Step("Writing the answer")
            case _:
                return None
        self._begun[text(call.get("id"))] = step
        return Step(step.doing)

    def _ends(self, result: Raw) -> Step | None:
        """Only what could really be read was looked at."""
        step = self._begun.pop(text(result.get("tool_use_id")), None)
        return step if step and step.looked and result.get("is_error") is not True else None

    def _inside(self, path: str) -> str:
        try:
            inner = os.path.relpath(os.path.realpath(os.path.join(self._folder, path)), self._folder)
        except ValueError:  # on another drive
            return ""
        return "" if inner.startswith("..") else inner.replace("\\", "/")

    def _concludes(self, said: Raw) -> None:
        found = mapping(said.get("structured_output"))
        answer = text(found.get("answer")).strip()
        if said.get("is_error") is not True and answer:
            used = tuple(note.removeprefix("note ").strip("[] ") for note in texts(found.get("used")))
            self.answer = Answer(answer, found.get("known") is True, used, _tokens(mapping(said.get("usage"))))
        else:
            self.problem = _problem(text(said.get("result")))


def _parts(said: Raw) -> list[Raw]:
    return [mapping(part) for part in items(mapping(said.get("message")).get("content"))]


def _tokens(usage: Raw) -> int:
    read = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    return sum(number(usage.get(name)) for name in read)


def _problem(said: str) -> str:
    if _LIMIT.search(said):
        return "Claude could not answer: your plan may have reached its limit."
    if _LOGIN.search(said):
        return "Claude Code is not logged in."
    return "Claude did not finish the answer."
