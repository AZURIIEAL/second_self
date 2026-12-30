"""Turn what another computer sent into models. What makes no sense is left out or cut to size."""

import re
from typing import Final

from second_self.team.application.dto.hello import Hello
from second_self.team.application.reading_in import greeting_of
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import LetterId, MemberId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer
from second_self.team.domain.models.letter import Letter
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.reply import Reply
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.infrastructure.network.addresses import is_near
from second_self.team.infrastructure.raw import Raw, items, mapping, number, text, texts

_PAIR: Final = re.compile(r"[0-9a-f]{32}")
_KEY: Final = re.compile(r"[0-9a-f]{64}")
_LONGEST: Final = 60_000  # letters of an answer
_LOOKED: Final = 60
_LETTERS: Final = 200
_OUTSIDE: Final = {
    QuestionState.ANSWERED, QuestionState.WAITING, QuestionState.REFUSED, QuestionState.STOPPED, QuestionState.FAILED,
}  # fmt: skip


def greeting_in(raw: Raw) -> Greeting:
    return greeting_of(
        Hello(text(raw.get("name")), text(raw.get("computer")), port_in(raw), texts(raw.get("projects")), text(raw.get("rule")))
    )


def port_in(raw: Raw) -> int:
    port = number(raw.get("port"))
    return port if 0 < port < 65536 else 0


def introduction_in(raw: Raw, address: str = "") -> Introduction | None:
    """`address` is where they were found, when that is known better here."""
    pair, key, place = text(raw.get("pair")), text(raw.get("key")), address or text(raw.get("address"))
    if not _PAIR.fullmatch(pair) or not _KEY.fullmatch(key) or not is_near(place) or not port_in(raw):
        return None
    return Introduction(
        pair=MemberId(pair),
        key=bytes.fromhex(key),
        name=plain_name(text(raw.get("name"))),
        computer=plain_name(text(raw.get("computer"))),
        address=place,
        port=port_in(raw),
    )


def reply_in(raw: Raw) -> Reply:
    return Reply(_state(raw), text(raw.get("text"))[:_LONGEST], _looked(raw))


def letters_in(raw: object, sender: Member) -> tuple[Letter, ...]:
    found = (_letter(mapping(item), sender) for item in items(raw)[:_LETTERS])
    return tuple(letter for letter in found if letter)


def _letter(raw: Raw, sender: Member) -> Letter | None:
    about: LateAnswer | Introduction | None = introduction_in(mapping(raw.get("acquaintance")))
    if about is None and text(raw.get("question")):
        said = text(raw.get("text"))[:_LONGEST]
        about = LateAnswer(text(raw.get("question")), _state(raw), said, _looked(raw), raw.get("correction") is True)
    return Letter(LetterId(text(raw.get("id"))), sender.id, about) if about and text(raw.get("id")) else None


def _state(raw: Raw) -> QuestionState:
    said = text(raw.get("state"))
    return next((state for state in _OUTSIDE if state.value == said), QuestionState.FAILED)


def _looked(raw: Raw) -> tuple[str, ...]:
    return tuple(plain_name(what, 200) for what in texts(raw.get("looked"))[:_LOOKED])
