"""Where computers are on this network."""

import os
import socket
from ipaddress import IPv4Address


def own_address() -> str | None:
    """Where others find this computer. SECOND_SELF_ADDRESS says it for a computer that is on several networks."""
    chosen = os.environ.get("SECOND_SELF_ADDRESS")
    if chosen:
        return chosen
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as line:
        try:
            line.connect(("192.0.2.1", 9))  # only asks which way it would go: nothing is sent
        except OSError:
            return None
        address: str = line.getsockname()[0]
        return address


def listening_address() -> str:
    return os.environ.get("SECOND_SELF_ADDRESS") or "0.0.0.0"


def is_near(address: str) -> bool:
    """On a network of its own, and not somewhere on the internet."""
    try:
        return not IPv4Address(address).is_global
    except ValueError:
        return False


def find_computer(name: str) -> str | None:
    """Where the computer with this name is now. Addresses change more often than names."""
    try:
        address = socket.gethostbyname(name) if name else ""
    except (OSError, UnicodeError):
        return None
    return address if is_near(address) else None
