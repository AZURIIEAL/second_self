import json
import sqlite3
from collections.abc import Iterable

from second_self.team.domain.models.ids import LetterId, MemberId, QuestionId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer
from second_self.team.domain.models.letter import Letter
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.ports.post_box import PostBox


class SqlitePostBox(PostBox):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def put(self, letter: Letter) -> None:
        with self._db:
            self._db.execute(
                "INSERT INTO letters (id, member, question, content) VALUES (?, ?, ?, ?)",
                (letter.id, letter.to, letter.question, _written(letter.about)),
            )

    def waiting_for(self, member: MemberId) -> list[Letter]:
        rows = self._db.execute("SELECT id, question, content FROM letters WHERE member = ? ORDER BY rowid", (member,))
        return [
            Letter(LetterId(id), member, _read(content), QuestionId(question) if question else None)
            for id, question, content in rows
        ]

    def handed_over(self, member: MemberId, letters: Iterable[LetterId]) -> None:
        with self._db:
            self._db.executemany("DELETE FROM letters WHERE member = ? AND id = ?", [(member, id) for id in letters])

    def clear(self, member: MemberId) -> None:
        with self._db:
            self._db.execute("DELETE FROM letters WHERE member = ?", (member,))


def _written(about: LateAnswer | Introduction) -> str:
    if isinstance(about, LateAnswer):
        late = [about.question, about.state.value, about.text, about.looked, about.correction]
        return json.dumps({"late": late}, ensure_ascii=False)
    who = [about.pair, about.key.hex(), about.name, about.computer, about.address, about.port]
    return json.dumps({"who": who}, ensure_ascii=False)


def _read(content: str) -> LateAnswer | Introduction:
    read = json.loads(content)
    if "late" in read:
        question, state, text, looked, correction = read["late"]
        return LateAnswer(question, QuestionState(state), text, tuple(looked), correction)
    pair, key, name, computer, address, port = read["who"]
    return Introduction(
        pair=MemberId(pair), key=bytes.fromhex(key), name=name, computer=computer, address=address, port=port
    )
