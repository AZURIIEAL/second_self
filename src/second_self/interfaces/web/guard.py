"""Who may use the page? Only the page itself, opened on this machine.

The page shows private history and can let an agent change files, and any website open in the
same browser can send requests to this machine. Three checks keep them out: a request has to be
addressed to this machine by name, a change has to come from the page, and all of it has to
show the key of this start (`key.py`).
"""

from collections.abc import Mapping
from typing import Final

KEY: Final = "X-Second-Self-Key"
HEADERS: Final[Mapping[str, str]] = {
    # The page can load nothing from elsewhere, so what it shows cannot leak that way either.
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


def is_allowed(method: str, headers: Mapping[str, str], port: int) -> bool:
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    host = headers.get("Host", "")
    if host not in hosts:
        return False  # another name can be made to point at this machine
    if method == "GET":
        return headers.get("Sec-Fetch-Site", "none") in ("same-origin", "none")
    return headers.get("Origin") == f"http://{host}" and headers.get("Content-Type") == "application/json"
