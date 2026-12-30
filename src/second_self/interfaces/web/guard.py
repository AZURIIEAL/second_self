"""Who may use the page? Only the page itself, opened on this machine.

The page shows private history, and any website open in the same browser can send requests to
this machine. Two checks keep them out: a request has to be addressed to this machine by
name, and a change has to come from the page.
"""

from collections.abc import Mapping
from typing import Final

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
