from pathlib import Path

from second_self.interfaces.cli.arguments import Arguments
from second_self.interfaces.cli.text import current_work_text, thread_line, thread_text
from second_self.interfaces.mcp.text import briefing_text, found_text
from second_self.memory.application.memory_actions import MemoryActions
from second_self.work.application.errors import NothingRemembered, WorkError
from second_self.work.application.work_actions import WorkActions


def run(typed: Arguments, work: WorkActions, memory: MemoryActions) -> None:
    """Carry out what was typed, and print the answer."""
    try:
        _run(typed, work, memory)
    except NothingRemembered as error:
        raise SystemExit(f"{error} Run: second-self sync") from None
    except WorkError as error:
        raise SystemExit(str(error)) from None


def _run(typed: Arguments, work: WorkActions, memory: MemoryActions) -> None:
    match typed.command:
        case "sync":
            print(f"{work.sync.execute()} new messages")
        case "now":
            print(current_work_text(work.see_current.execute()))
        case "context":
            print(briefing_text(memory.brief.execute(str(Path.cwd()))))
        case "search":
            question = " ".join(typed.words)
            print(found_text(question, memory.search.execute(question)))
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
