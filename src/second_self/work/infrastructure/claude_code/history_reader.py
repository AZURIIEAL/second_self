from pathlib import Path

from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.ports.history_source import HistorySource
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.claude_code.project_finder import ProjectFinder
from second_self.work.infrastructure.claude_code.prompt_cleaner import clean_prompt
from second_self.work.infrastructure.claude_code.record_parser import parse_record
from second_self.work.infrastructure.claude_code.turn_builder import TurnBuilder


class ClaudeCodeHistory(HistorySource):
    """The sessions Claude Code keeps on this machine.

    Automated messages (task notifications, summaries, resumes) are not turns, since
    Mnemosyne learns only from what the developer said and did.
    """

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def read(self) -> list[Turn]:
        builders: list[TurnBuilder] = []
        folders: set[str] = set()
        seen: set[str] = set()
        titles: dict[SessionId, str] = {}
        for path in sorted(self._folder.glob("*/*.jsonl")):
            session = SessionId(path.stem)
            current: TurnBuilder | None = None
            start = ""
            with path.open(encoding="utf-8", errors="replace") as lines:
                for line in lines:
                    record = parse_record(line)
                    if record is None:
                        continue
                    if record.kind == "ai-title":
                        titles[session] = record.title
                    if record.is_side_task or record.timestamp is None:
                        continue
                    if not start and record.folder:
                        start = normalise_path(record.folder)
                        folders.add(start)
                    if record.is_prompt:
                        if record.id in seen:  # a resumed session repeats its past
                            current = None
                            continue
                        seen.add(record.id)
                        text = clean_prompt(record.text)
                        if text:
                            current = TurnBuilder(record, text, session, start)
                            builders.append(current)
                    elif current and record.kind in ("user", "assistant"):
                        current.follow(record)
        builders.sort(key=lambda builder: builder.at)
        projects = ProjectFinder(folders)
        # Only the first turn of a session carries its title.
        return [builder.build(projects, titles.pop(builder.session, "")) for builder in builders]
