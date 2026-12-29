"""How well do the threads match what really happened?

Compares the tracker with hand-marked answers in data/labels.json, and with the simple
rule "one session is one task". With --fit it also searches for better weights and
prints them; that takes a few minutes. Score a project you did not fit on, or the
result will look better than it is.
"""

import argparse
import json
from dataclasses import asdict

from evaluation.agreement import Agreement
from evaluation.fitting import fit_weights
from evaluation.labelled_history import LabelledHistory
from second_self.bootstrap import data_folder, database_file
from second_self.work.domain.models.weights import Weights
from second_self.work.domain.services.tracker import track


class Arguments(argparse.Namespace):
    fit: bool
    leave_out: str


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit", action="store_true")
    parser.add_argument("--leave-out", default="", help="a project to keep out of the fit")
    typed = parser.parse_args(namespace=Arguments())

    history = LabelledHistory.load(database_file(), data_folder() / "labels.json")
    weights = fitted_without(history, typed.leave_out) if typed.fit else Weights()
    placed = track(history.turns, weights).placed
    sessions = {turn.id: turn.session for turn in history.turns}
    print(f"{'':12}{'threads':>8}{'session':>9}{'messages':>10}")
    for project, truth in history.by_project().items():
        threads, simple = Agreement.between(placed, truth), Agreement.between(sessions, truth)
        print(f"{project:12}{threads.score:8.2f}{simple.score:9.2f}{len(truth):10}")


def fitted_without(history: LabelledHistory, project: str) -> Weights:
    known = {turn: name for turn, name in history.truth.items() if name.split(":")[0] != project}
    weights = fit_weights([turn for turn in history.turns if turn.id in known], known)
    print(json.dumps({name: round(value, 4) for name, value in asdict(weights).items()}, indent=2))
    return weights


if __name__ == "__main__":
    main()
