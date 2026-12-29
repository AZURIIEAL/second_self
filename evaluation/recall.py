"""Does searching find the right work?

The title an agent gave to a past session is used as the question, and the work done in
that session is the right answer. Titles are never searched, so nothing is given away.
The same questions are asked again with typing mistakes. Questions about things that
were never done should fit worse than the others, so that an agent can tell.
"""

import random
import statistics
from collections.abc import Sequence

from second_self.bootstrap import database_file, open_work
from second_self.memory.application.use_cases.search_memory import memories_of
from second_self.memory.domain.services.memory_search import MemorySearch
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.infrastructure.sqlite.database import connect

UNKNOWN = (
    "kubernetes ingress certificate renewal",
    "knitting pattern for a winter scarf",
    "bluetooth driver for the linux kernel",
    "translate the legal contract to japanese",
    "tax return for my rental apartment",
    "unity shader for ocean waves",
)


def main() -> None:
    with open_work() as work:
        threads = work.read_threads.execute()
    questions = titled_sessions()
    search = MemorySearch([memory for thread in threads for memory in memories_of(thread)])
    print(f"{len(questions)} questions, {len(threads)} pieces of work")
    print(f"{'':12}{'first':>8}{'in 5':>8}")
    misspelled = [(misspell(title, random.Random(n)), messages) for n in range(3) for title, messages in questions]
    for name, asked in (("as written", questions), ("misspelled", misspelled)):
        places = [place(search, threads, title, messages) for title, messages in asked]
        print(f"{name:12}{share(places, 1):8.2f}{share(places, 5):8.2f}")
    known, unknown = fit(search, [title for title, _ in questions]), fit(search, UNKNOWN)
    print(f"the best answer speaks to {known:.0%} of a question about past work, and {unknown:.0%} of any other")


def fit(search: MemorySearch, questions: Sequence[str]) -> float:
    return statistics.median(max((m.covers for m in search.matches(question)), default=0.0) for question in questions)


def titled_sessions() -> list[tuple[str, set[str]]]:
    """Each session's title, with the messages sent in it."""
    db = connect(database_file())
    rows: list[tuple[str, str]] = db.execute("SELECT session, title FROM turns WHERE title != '' ORDER BY at").fetchall()
    found = [(title, {row[0] for row in db.execute("SELECT id FROM turns WHERE session = ?", (s,))}) for s, title in rows]
    db.close()
    return found


def place(search: MemorySearch, threads: Sequence[ThreadDetail], question: str, messages: set[str]) -> int:
    """At which place the first right answer stands, or 99."""
    right = {t.thread.id for t in threads if messages.intersection(exchange.id for exchange in t.exchanges)}
    found = [match.thread for match in search.threads(question)]
    return next((number for number, thread in enumerate(found, 1) if thread in right), 99)


def share(places: Sequence[int], within: int) -> float:
    return sum(number <= within for number in places) / len(places)


def misspell(text: str, rng: random.Random) -> str:
    """Half of the longer words get a swapped, missing or doubled letter."""
    words: list[str] = []
    for word in text.split():
        if len(word) > 3 and rng.random() < 0.5:
            i = rng.randrange(1, len(word) - 1)
            swapped = word[:i] + word[i + 1] + word[i] + word[i + 2 :]
            word = rng.choice((swapped, word[:i] + word[i + 1 :], word[:i] + word[i] + word[i:]))
        words.append(word)
    return " ".join(words)


if __name__ == "__main__":
    main()
