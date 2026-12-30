"""An invitation as a code that can be read aloud: 32 letters and digits that are hard to mix up."""

from typing import Final

from second_self.team.domain.models.invitation import Invitation

SECRET: Final = 12  # bytes, too many to guess
_LETTERS: Final = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # without I, L, O and U
_ALIKE: Final = str.maketrans("ILO", "110")
_LENGTH: Final = 32
_CHECK: Final = 65521  # the largest prime of two bytes: it notices a wrong letter, and two that changed places


def write_code(invitation: Invitation) -> str:
    numbers = [int(part) for part in invitation.address.split(".")]
    said = int.from_bytes(bytes(numbers) + invitation.port.to_bytes(2) + invitation.secret)
    whole = (said << 16) + said % _CHECK
    letters = "".join(_LETTERS[(whole >> 5 * place) & 31] for place in reversed(range(_LENGTH)))
    return "-".join(letters[start : start + 4] for start in range(0, _LENGTH, 4))


def read_code(code: str, until: float) -> Invitation | None:
    """Nothing when it is not a code, or was mistyped."""
    letters = "".join(letter for letter in code.upper().translate(_ALIKE) if letter.isalnum())
    if len(letters) != _LENGTH or any(letter not in _LETTERS for letter in letters):
        return None
    whole = 0
    for letter in letters:
        whole = whole * 32 + _LETTERS.index(letter)
    said, check = whole >> 16, whole & 0xFFFF
    if said % _CHECK != check:
        return None
    content = said.to_bytes(6 + SECRET)
    return Invitation(".".join(map(str, content[:4])), int.from_bytes(content[4:6]), content[6:], until)
