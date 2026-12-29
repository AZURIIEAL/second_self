"""Does knowing the developer help to predict what they choose?

An agent asked the developer real questions in the past, with a few options each. A fresh
agent has to say what they picked, once knowing nothing and once knowing their traits. The
traits are learned only from other projects, so the answer is never among the evidence.

This is the one check that uses a model: your past messages go to Claude, where they came from.
Options lose their "(Recommended)" and are shuffled, the same way for both.
"""

import json
import random
import re
import statistics
from collections.abc import Mapping, Sequence
from contextlib import closing

from evaluation.fresh_agent import ask_all, json_part
from evaluation.learning import Learned, note_all, question_about
from second_self.bootstrap import database_file
from second_self.interfaces.portrait_text import portrait_text
from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.relocation import relocate
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.project_move_repository import SqliteProjectMoveRepository
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository

ROUNDS = 5
_FACTS = ("career-ops",)  # asked for facts such as a notice period, which no taste can predict
_HINT = re.compile(r"\s*\(recommended\)", re.IGNORECASE)

_TASK = """A developer's coding agent asked them the questions below while working on "{project}". For each one, say
which option they picked. If they could pick several, name the one they most surely picked.
{known}
{questions}

Answer with JSON only: a list with the number of one option for each question, in order, such as [2, 1]."""


def main() -> None:
    turns = past_turns()
    asked = choices_by_project(turns)
    others = {project: [turn for turn in turns if turn.project != project] for project in asked}
    rounds = [(project, number) for project in asked for number in range(ROUNDS)]
    # Learning takes longest, so the questions that do not need it are asked at the same time.
    first = ask_all([*map(question_about, others.values()), *(question(p, asked[p], None, n) for p, n in rounds)])
    learned = dict(zip(others, map(note_all, others.values(), first)))
    answers = {False: first[len(others) :], True: ask_all([question(p, asked[p], learned[p], n) for p, n in rounds])}
    shares = {knows: shares_right(asked, dict(zip(rounds, given))) for knows, given in answers.items()}

    print(f"{'':24}{'choices':>8}{'by luck':>9}{'knowing nothing':>17}{'knowing traits':>16}")
    rows = {p: list(zip(map(luck, asked[p]), shares[False][p], shares[True][p])) for p in asked}
    for project, row in rows.items():
        print(line(short(project), row))
    every = [scores for row in rows.values() for scores in row]
    print(line("all", every))
    better, worse = sum(k > n for _, n, k in every), sum(k < n for _, n, k in every)
    print(f"Knowing the traits helped with {better} choices and hurt with {worse}.")
    for project, row in rows.items():
        for choice, (_, without, using) in zip(asked[project], row):
            if using != without:
                print(f"  {without:.1f} to {using:.1f}  {short(project)}: {' '.join(choice.question.split())[:90]} → {choice.picked}")
    for project, found in learned.items():
        print(f"\nlearned without {short(project)} ({len(found.refused)} false quotes refused)")
        print("\n".join(f"  {trait.occasions}x {trait.statement}" for trait in found.traits))


def short(project: str) -> str:
    return project.rsplit("/", 1)[-1]


def shares_right(
    asked: Mapping[str, Sequence[Choice]], answers: Mapping[tuple[str, int], str]
) -> dict[str, list[float]]:
    """For each choice, in how many of the rounds it was predicted."""
    found: dict[str, list[float]] = {}
    for project, choices in asked.items():
        rounds = [hits(choices, answers[project, number], number) for number in range(ROUNDS)]
        found[project] = [statistics.mean(choice) for choice in zip(*rounds)]
    return found


def past_turns() -> list[Turn]:
    with closing(connect(database_file())) as db:
        turns = relocate(SqliteTurnRepository(db).all(), SqliteProjectMoveRepository(db).all())
    return [turn for turn in turns if not turn.only_memory]


def choices_by_project(turns: Sequence[Turn]) -> dict[str, list[Choice]]:
    """Those where at least one of the options was picked, and at least one was not."""
    asked: dict[str, list[Choice]] = {}
    for turn in turns:
        fit = [choice for choice in turn.choices if 0 < len(picked(choice)) < len(choice.options)]
        if fit and short(turn.project) not in _FACTS:
            asked.setdefault(turn.project, []).extend(fit)
    return asked


def picked(choice: Choice) -> set[str]:
    return {option for option in choice.options if option in choice.picked}


def luck(choice: Choice) -> float:
    return len(picked(choice)) / len(choice.options)


def shuffled(choice: Choice, number: int) -> list[str]:
    return random.Random(f"{number} {choice.question}").sample(choice.options, len(choice.options))


def question(project: str, choices: Sequence[Choice], learned: Learned | None, number: int) -> str:
    known = f"\nWhat is known about this developer:\n\n{portrait_text(learned.traits)}\n" if learned else ""
    questions = [
        f"{place}. {_HINT.sub('', choice.question)}\n"
        + "\n".join(f"   {n}) {_HINT.sub('', option)}" for n, option in enumerate(shuffled(choice, number), 1))
        for place, choice in enumerate(choices, 1)
    ]
    return _TASK.format(project=short(project), known=known, questions="\n\n".join(questions))


def hits(choices: Sequence[Choice], answer: str, number: int) -> list[bool]:
    guesses: list[int] = json.loads(json_part(answer))
    if len(guesses) != len(choices):
        raise ValueError(f"{len(guesses)} answers to {len(choices)} questions: {answer[:200]}")
    return [
        0 < guess <= len(choice.options) and shuffled(choice, number)[guess - 1] in picked(choice)
        for guess, choice in zip(guesses, choices)
    ]


def line(name: str, rows: Sequence[tuple[float, float, float]]) -> str:
    by_luck, without, using = (statistics.mean(column) for column in zip(*rows))
    return f"{name:24}{len(rows):8}{by_luck:9.2f}{without:17.2f}{using:16.2f}"


if __name__ == "__main__":
    main()
