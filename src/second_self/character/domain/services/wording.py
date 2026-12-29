"""Compare statements by what they say, not by how they are typed."""

import re


def same_words(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", text.lower()))
