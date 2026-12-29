"""Logistic regression: learn the chance of something from past examples of it."""

import math
from collections import Counter
from collections.abc import Sequence
from typing import TypeAlias

Example: TypeAlias = tuple[tuple[float, ...], bool]


def chance(weights: Sequence[float], signs: Sequence[float]) -> float:
    z = sum(w * v for w, v in zip(weights, signs))
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def fit_chance(examples: Sequence[Example], prior: Sequence[float], trust: float = 20.0) -> tuple[float, ...]:
    """Newton's method, held near the prior until there is evidence."""
    w, n = list(prior), len(prior)
    distinct = Counter(examples)  # the same example many times is worked out once
    for _ in range(12):
        slope = [-trust * (w[i] - prior[i]) for i in range(n)]
        curve = [[trust if i == j else 0.0 for j in range(n)] for i in range(n)]
        for (x, y), times in distinct.items():
            p = chance(w, x)
            pull, bend = times * (y - p), times * p * (1 - p)
            for i, value in enumerate(x):
                slope[i] += pull * value
                row, bent = curve[i], bend * value
                for j, other in enumerate(x):
                    row[j] += bent * other
        step = _solve(curve, slope)
        w = [a + b for a, b in zip(w, step)]
        if max(map(abs, step)) < 1e-5:
            break
    return tuple(w)


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]
