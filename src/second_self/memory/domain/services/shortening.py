"""Say the same in less room."""


def shorten(text: str, room: int) -> str:
    """The start of the text, cut where a line, sentence or word ends."""
    text = text.strip()
    if len(text) <= room:
        return text
    start = text[: max(0, room - 2)]
    for end in ("\n", ". ", " "):
        cut = start.rfind(end)
        if cut >= room * 0.5:
            return start[: cut + 1].rstrip() + " …"
    return start.rstrip() + " …"
