"""Does the memory make an answer to a colleague better than the code alone?

    python -m evaluation.answers

Takes ten pieces of work the developer finished, and has a fresh Claude think of what the agent of a colleague would ask
about each. The answering agent then answers twice: once as it does for the group, and once with the code but without the
memory. Both answers go side by side into `data/answers.html`, in an order that says nothing. Only the developer can judge
them, so the page asks for that, and counts at the end.

Your past work and code go to Claude for this, through your own Claude Code, and it uses some of your plan.
"""

import html
import os
import random
import re
import tempfile
from collections import Counter
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import NamedTuple

from evaluation.fresh_agent import ask_all
from second_self.bootstrap import data_folder, open_work, own_addresses, remembering
from second_self.conversation.infrastructure.claude_code.environment import fresh_environment
from second_self.conversation.infrastructure.claude_code.program import find_claude
from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.team.application.memory_text import memory_text
from second_self.team.domain.models.task import Task
from second_self.team.infrastructure.claude_code.claude_answerer import ClaudeAnswerer
from second_self.team.infrastructure.throwaway_folders import ThrowawayFolders
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.work_actions import WorkActions
from second_self.work.infrastructure.redaction import redact

HOW_MANY = 10
AT_ONCE = 7
_FROM_ONE_PROJECT = 3
_FACTS = ("career-ops",)  # about the developer as a person, which nobody else has to ask about
_LONGEST = 120  # seconds
_ASK = """A developer finished this piece of work in the project "{project}":

{said}

Files that changed: {files}

A colleague works on another branch, and their work touches this. They have not seen the conversation above. Write the one
question their coding agent would most want answered before it builds on this: how something works, what to use, why it was
done this way, or what is still missing. Ask about one thing, in one or two plain sentences. Do not ask what was changed,
committed or merged. Do not mention the conversation, and do not give away what you know from it. Write only the question."""


class Question(NamedTuple):
    project: str
    text: str


class Pair(NamedTuple):
    question: Question
    with_memory: str
    code_only: str


def main() -> None:
    with open_work() as work, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        chosen = list(_finished_work(work, Path(place)))
        asked = ask_all([_prompt(detail) for detail in chosen])
        questions = [Question(detail.thread.project, " ".join(text.split())) for detail, text in zip(chosen, asked)]
        remember, scratch = remembering(work).remember_project, ThrowawayFolders()
        tasks = [
            _task(work, question, scratch.make(), remember.execute(question.text, question.project) if known else None)
            for question in questions
            for known in (True, False)
        ]
        try:
            with ThreadPoolExecutor(AT_ONCE) as pool:
                answers = list(pool.map(_answer, tasks))
        finally:
            for task in tasks:
                scratch.clear(task.folder)
    pairs = [Pair(question, *answers[2 * n : 2 * n + 2]) for n, question in enumerate(questions)]
    page = data_folder() / "answers.html"
    page.write_text(_page(pairs), encoding="utf-8")
    print(f"{len(pairs)} questions about {len({q.project for q in questions})} projects. Judge them here: {page}")


def _finished_work(work: WorkActions, place: Path) -> Iterator[ThreadDetail]:
    """The pieces with most in them, from projects that have code to look at."""
    has_code: dict[str, bool] = {}
    taken: Counter[str] = Counter()
    for detail in sorted(work.read_threads.execute(), key=lambda detail: -sum(len(e.changed) for e in detail.exchanges)):
        project = detail.thread.project
        if detail.thread.unfinished or not any(e.changed for e in detail.exchanges) or Path(project).name in _FACTS:
            continue
        if taken[project] == _FROM_ONE_PROJECT or taken.total() == HOW_MANY:
            continue
        if project not in has_code:
            folder = place / f"try-{len(has_code)}"
            folder.mkdir()
            has_code[project] = Path(project).is_dir() and work.copy.execute(project, str(folder)) is not None
        if has_code[project]:
            taken[project] += 1
            yield detail


def _prompt(detail: ThreadDetail) -> str:
    said = "\n\n".join(f"Developer: {e.asked[:500]}\nAgent: {e.outcome[:900]}" for e in detail.exchanges if e.is_work)[:9000]
    files = dict.fromkeys(Path(file).name for e in detail.exchanges for file in e.changed)
    return _ASK.format(project=Path(detail.thread.project).name, said=said, files=", ".join(list(files)[:20]))


def _task(work: WorkActions, question: Question, folder: str, memory: ProjectMemory | None) -> Task:
    version = work.copy.execute(question.project, folder) or ""
    return Task(
        question=question.text, asked_by="Sam", developer="Abe", project=Path(question.project).name, folder=folder,
        version=version, memory=memory_text(memory) if memory else "", longest=_LONGEST,
    )  # fmt: skip


def _answer(task: Task) -> str:
    reading = ClaudeAnswerer(find_claude, partial(fresh_environment, os.environ), own_addresses).begin(task)
    for _ in reading.steps():
        pass
    answer = reading.answer()
    return redact(answer.text) if answer else f"(No answer: {reading.problem})"


def _page(pairs: Sequence[Pair]) -> str:
    order, blocks = random.Random(), []
    for n, pair in enumerate(pairs, 1):
        sides = [("memory", pair.with_memory), ("code", pair.code_only)]
        order.shuffle(sides)
        choices = (("Left is better", sides[0][0]), ("About the same", "same"), ("Right is better", sides[1][0]))
        blocks.append(
            f"<section><h2>{n}. {html.escape(Path(pair.question.project).name)}</h2><p class=q>{_shown(pair.question.text)}</p>"
            f"<div class=two>{''.join(f'<article>{_shown(text)}</article>' for _, text in sides)}</div>"
            f"<p>{''.join(f'<label><input type=radio name=q{n} value={value}> {label}</label>' for label, value in choices)}</p></section>"
        )
    return _PAGE.replace("{blocks}", "".join(blocks)).replace("{count}", str(len(pairs)))


def _shown(text: str) -> str:
    text = re.sub(r"```\w*\n(.*?)```", r"<pre>\1</pre>", html.escape(text), flags=re.S)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text))


_PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Which answer is better?</title>
<style>
:root{color-scheme:light dark}
body{max-width:1240px;margin:40px auto;padding:0 20px 90px;font:16px/1.55 system-ui,sans-serif}
section{margin:44px 0;border-top:1px solid #8885}h2{font-size:18px}.q{font-size:18px;font-weight:600;max-width:75ch}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:20px}
article{padding:16px 18px;border:1px solid #8886;border-radius:10px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px}
pre{overflow-x:auto;white-space:pre}label{display:inline-block;margin:0 22px 8px 0;padding:6px 0;cursor:pointer}
footer{position:fixed;inset:auto 0 0;padding:14px 20px;background:Canvas;border-top:1px solid #8886;text-align:center}
</style>
<h1>Which answer is better?</h1>
<p>Imagine you are the colleague who asked. One answer was written with your memory, the other from the code alone. Which one is
which is only told once you have judged all of them.</p>
{blocks}<footer role=status>0 of {count} judged</footer>
<script>
addEventListener("change", () => {
  const picked = [...document.querySelectorAll("input:checked")].map((input) => input.value);
  const won = (side) => picked.filter((value) => value === side).length;
  document.querySelector("footer").textContent = picked.length < {count} ? `${picked.length} of {count} judged`
    : `With memory was better ${won("memory")} times, the code alone ${won("code")} times, and ${won("same")} were about the same.`;
});
</script>"""


if __name__ == "__main__":
    main()
