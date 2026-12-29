from collections.abc import Mapping
from pathlib import Path

from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.claude_code.models.record import Record
from second_self.work.infrastructure.claude_code.project_finder import ProjectFinder
from second_self.work.infrastructure.claude_code.prompt_cleaner import clean_prompt
from second_self.work.infrastructure.claude_code.record_parser import parse_record
from second_self.work.infrastructure.claude_code.turn_builder import TurnBuilder


class SessionReader:
    """Reads session files one by one and collects their turns.

    Automated messages (task notifications, summaries, resumes) are not turns, since
    Mnemosyne learns only from what the developer said and did.
    """

    def __init__(self, owners: Mapping[str, str]) -> None:
        """`owners` says which session each stored message belongs to."""
        self.folders: dict[str, str] = {}  # file -> where its session was started
        self._owners = dict(owners)
        self._seen: set[str] = set()
        self._builders: list[TurnBuilder] = []
        self._titles: dict[SessionId, str] = {}

    def read(self, name: str, path: Path) -> None:
        session = SessionId(path.stem)
        current: TurnBuilder | None = None
        folder = ""
        with path.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                record = parse_record(line)
                if record is None:
                    continue
                if record.kind == "ai-title":
                    self._titles[session] = record.title
                if record.is_side_task or record.timestamp is None:
                    continue
                if not folder and record.folder:
                    folder = normalise_path(record.folder)
                if record.is_prompt:
                    current = self._open(record, session, folder, current)
                elif current and record.kind in ("user", "assistant"):
                    current.follow(record)
        self.folders[name] = folder

    def turns(self, projects: ProjectFinder) -> list[Turn]:
        """Everything read so far, in the order it happened."""
        titles = dict(self._titles)
        # Only the first turn of a session carries its title.
        in_order = sorted(self._builders, key=lambda builder: builder.at)
        return [builder.build(projects, titles.pop(builder.session, "")) for builder in in_order]

    def _open(
        self, prompt: Record, session: SessionId, folder: str, current: TurnBuilder | None
    ) -> TurnBuilder | None:
        """Start a turn. An automatic message starts none, and leaves the current one open."""
        if prompt.id in self._seen or self._owners.setdefault(prompt.id, session) != session:
            return None  # a resumed session repeats the past, often that of another
        self._seen.add(prompt.id)
        text = clean_prompt(prompt.text)
        if not text:
            return current
        self._builders.append(TurnBuilder(prompt, text, session, folder))
        return self._builders[-1]
