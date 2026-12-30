from pathlib import Path

from second_self.character.application.character_actions import CharacterActions
from second_self.character.application.errors import CharacterError
from second_self.interfaces.cli.arguments import Arguments
from second_self.interfaces.cli.text import current_work_text, thread_line, thread_text
from second_self.interfaces.mcp.text import briefing_text, found_text
from second_self.interfaces.open_text import open_line, own_commit_line
from second_self.interfaces.portrait_text import portrait_text, trait_line
from second_self.memory.application.memory_actions import MemoryActions
from second_self.work.application.errors import NothingRemembered, WorkError
from second_self.work.application.work_actions import WorkActions


def run(typed: Arguments, work: WorkActions, memory: MemoryActions, character: CharacterActions) -> None:
    """Carry out what was typed, and print the answer."""
    try:
        _run(typed, work, memory, character)
    except NothingRemembered as error:
        raise SystemExit(f"{error} Run: second-self sync") from None
    except (WorkError, CharacterError) as error:
        raise SystemExit(str(error)) from None


def _run(typed: Arguments, work: WorkActions, memory: MemoryActions, character: CharacterActions) -> None:
    match typed.command:
        case "sync":
            print(f"{work.catch_up.execute()} new messages")
        case "now":
            print(current_work_text(work.see_current.execute()))
        case "open":
            work.catch_up.execute()
            for end in work.see_open.execute():
                print(open_line(end) + (f" [{end.message[:8]}]" if end.message else ""))
            for commit in work.see_own_commits.execute():
                print(f"by you, without an agent: {own_commit_line(commit)}")
        case "settled":
            work.settle.execute(typed.message, settled=True)
        case "context":
            print(briefing_text(memory.brief.execute(str(Path.cwd()))))
        case "search":
            question = " ".join(typed.words)
            print(found_text(question, memory.search.execute(question)))
        case "me":
            print(portrait_text(character.know.execute(only_earned=False)))
        case "agree":
            print(trait_line(character.confirm.execute(typed.trait)))
        case "reject":
            print(f"Forgotten, and not to be learned again: {character.reject.execute(typed.trait).statement}")
        case "correct":
            print(trait_line(character.correct.execute(typed.trait, typed.statement)))
        case "threads":
            for thread in work.list_threads.execute(with_archive=typed.all):
                print(thread_line(thread))
        case "show":
            print(thread_text(work.show.execute(typed.thread)))
        case "pin" | "unpin":
            work.pin.execute(typed.thread, pinned=typed.command == "pin")
        case "done":
            work.finish.execute(typed.thread)
        case "rename":
            work.rename.execute(typed.thread, typed.name)
        case "move":
            work.move_message.execute(typed.message, None if typed.thread == "new" else typed.thread)
        case "merge":
            work.merge.execute(typed.thread, typed.into)
        case "moved":
            work.relocate.execute(typed.old, typed.new)
        case unknown:
            raise AssertionError(f"{unknown} is offered but not carried out")
