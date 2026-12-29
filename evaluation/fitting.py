import random
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import fields, replace

from evaluation.agreement import Agreement
from second_self.work.domain.models.ids import TurnId
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.weights import Weights
from second_self.work.domain.services.tracker import track
from second_self.work.domain.services.word_pieces import wording_of


def fit_weights(turns: Sequence[Turn], truth: Mapping[TurnId, str], rounds: int = 400, seed: int = 7) -> Weights:
    """Adjust the weights until the threads agree with the truth as well as they can.

    A plain random walk: try a small change, keep it if it helps. The pull towards the
    starting weights keeps a few unusual examples from bending everything.
    """
    rng = random.Random(seed)
    start = Weights()
    wordings = {turn.id: wording_of(turn) for turn in turns}
    names = [field.name for field in fields(Weights)]
    projects: dict[str, dict[TurnId, str]] = defaultdict(dict)
    for turn in turns:
        if turn.id in truth:
            projects[turn.project][turn.id] = truth[turn.id]

    def weight(weights: Weights, name: str) -> float:
        value: float = getattr(weights, name)
        return value

    def worth(weights: Weights) -> float:
        drift = sum((weight(weights, name) - weight(start, name)) ** 2 for name in names)
        placed = track(turns, weights, wordings=wordings).placed
        # Projects count equally, so that one big project cannot decide everything.
        scores = [Agreement.between(placed, part).score for part in projects.values()]
        return sum(scores) / len(scores) - 0.005 * drift

    best, best_worth = start, worth(start)
    for i in range(rounds):
        size = 0.6 * (1 - i / rounds) + 0.05
        change = {name: weight(best, name) + rng.gauss(0, size) for name in rng.sample(names, rng.choice((1, 2, 3)))}
        trial = replace(best, **change)
        trial_worth = worth(trial)
        if trial_worth > best_worth:
            best, best_worth = trial, trial_worth
    return best
