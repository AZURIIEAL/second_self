"""Do agents work more the way the developer likes, once they can ask Second Self?

A fresh Claude does the same small jobs, alone and with Second Self connected. Nothing tells
it to ask Second Self beyond what every connected agent reads, so forgetting to ask counts too.
This shows whether agents follow what is known. It does not show whether what is known is
right: only the developer can say that. It uses your own Claude Code, and some of your plan.
"""

import sys
import tempfile
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

from evaluation.jobs import JOBS, Job, set_up
from evaluation.working_agent import Worked, memory_without, work

AT_ONCE = 16
_ABOUT_THIS = ("second_self", "artemis", "artis")


class Run(NamedTuple):
    job: Job
    connected: bool
    done: Worked


def main(rounds: int) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        folder = Path(place)
        (folder / "memory").mkdir()
        memory = memory_without(_ABOUT_THIS, folder / "memory")
        plan = [(job, connected, n) for n in range(rounds) for job in JOBS for connected in (False, True)]
        projects = [set_up(job, folder / str(at)) for at, (job, _, _) in enumerate(plan)]
        with ThreadPoolExecutor(AT_ONCE) as pool:
            jobs = [pool.submit(work, at, job.asked, memory if on else None) for at, (job, on, _) in zip(projects, plan)]
            runs = [Run(job, on, waiting.result()) for (job, on, _), waiting in zip(plan, jobs)]
        report(runs)


def report(runs: Sequence[Run]) -> None:
    print(f"{'':36}{'alone':>8}{'connected':>11}")
    totals = {False: 0.0, True: 0.0}
    likes = [(job, name, met) for job in JOBS for name, met in job.likes.items()]
    for job, name, met in likes:
        shares: dict[bool, float] = {}
        for connected in (False, True):
            results = [met(run.done) for run in runs if run.job is job and run.connected == connected]
            shares[connected] = sum(results) / len(results)
            totals[connected] += shares[connected] / len(likes)
        print(f"{name:36}{shares[False]:8.0%}{shares[True]:11.0%}")
    print(f"{'all':36}{totals[False]:8.0%}{totals[True]:11.0%}")
    connected_runs = [run for run in runs if run.connected]
    print(f"Connected agents looked at what is known in {sum(r.done.looked for r in connected_runs)} of {len(connected_runs)} jobs.")
    for job in JOBS:
        looked = [run.done.looked for run in connected_runs if run.job is job]
        print(f"  {sum(looked)} of {len(looked)}  {job.asked}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
