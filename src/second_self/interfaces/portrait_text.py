"""Write what is known about the developer, for them and for agents alike."""

from collections.abc import Sequence
from datetime import datetime

from second_self.character.application.dto.known_trait import KnownTrait


def portrait_text(traits: Sequence[KnownTrait]) -> str:
    if not traits:
        return "Nothing is known about the developer yet."
    parts: list[str] = []
    for title, standing in (("Known", "earned"), ("Noticed, but not sure yet", "noticed")):
        found = [trait for trait in traits if trait.standing == standing]
        if found:
            parts.append(f"# {title}\n\n" + "\n".join(map(_with_evidence, found)))
    return "\n\n".join(parts)


def summary_text(traits: Sequence[KnownTrait]) -> str:
    known = "\n".join(f"- {trait.statement}" for trait in traits)
    return f"# How the developer likes to work\n\n{known}\n\nThis says little about their taste. Ask when that decides."


def trait_line(trait: KnownTrait) -> str:
    times = "once" if trait.occasions == 1 else f"in {trait.occasions} sessions"
    sure = "confirmed by the developer" if trait.confirmed else f"shown {times}"
    return f"{trait.statement} [id {trait.id[:6]}] ({trait.standing}; {sure})"


def _with_evidence(trait: KnownTrait) -> str:
    said = [f'  - {datetime.fromtimestamp(s.at):%Y-%m-%d}: "{" ".join(s.quote.split())}"' for s in trait.evidence]
    return "\n".join([f"- {trait_line(trait)}", *said])
