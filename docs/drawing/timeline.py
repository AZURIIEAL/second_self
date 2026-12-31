"""When things happen in a diagram. It plays with CSS alone, because GitHub allows no scripts in a picture."""

from collections.abc import Iterable, Sequence
from typing import TypeAlias

Frame: TypeAlias = tuple[float, str]  # a second, and the CSS at that moment
Window: TypeAlias = tuple[float, float]


class Timeline:
    """One loop of an animation. Each method returns a class name that plays it. Times are in seconds."""

    def __init__(self, seconds: float) -> None:
        self.seconds = seconds
        self._rules: list[str] = []

    def animate(self, frames: Sequence[Frame]) -> str:
        times = [time for time, _ in frames]
        if times != sorted(times) or times[-1] > self.seconds + 0.001:
            raise ValueError(f"These moments are out of order, or later than {self.seconds} seconds: {times}")
        name = f"a{len(self._rules)}"
        body = "".join(f"{100 * min(time / self.seconds, 1):.3f}%{{{css}}}" for time, css in frames)
        self._rules.append(
            f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {self.seconds:g}s linear infinite}}"
        )
        return name

    def lit(self, windows: Iterable[Window], fade_in: float = 0.12, fade_out: float = 0.45) -> str:
        """Visible only in these windows."""
        frames: list[Frame] = [(0, "opacity:0")]
        for start, end in windows:
            frames += [(start, "opacity:0"), (start + fade_in, "opacity:1"), (end, "opacity:1"), (end + fade_out, "opacity:0")]
        return self.animate([*frames, (self.seconds, "opacity:0")])

    def from_then_on(self, start: float) -> str:
        """Hidden until `start`, then there until the loop begins again."""
        end = self.seconds
        return self.animate(
            [(0, "opacity:0"), (start, "opacity:0"), (start + 0.25, "opacity:1"), (end - 0.4, "opacity:1"), (end, "opacity:0")]
        )

    def through(self, values: Sequence[tuple[float, str]], takes: float = 0.6) -> str:
        """From one state to the next. Each (second, css) is where a change begins, and `takes` is how long it lasts."""
        frames: list[Frame] = [(0, values[0][1])]
        for (_, before), (at, after) in zip(values, values[1:]):
            frames += [(at, before), (at + takes, after)]
        return self.animate([*frames, (self.seconds, values[-1][1])])

    def css(self) -> str:
        still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return "\n".join([*self._rules, still])
