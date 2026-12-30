"""An encrypted line between two computers that share a key.

The key does both jobs: it encrypts, and it proves who is on the other side. So there are no
certificates and no passwords, and without the key there is nothing to talk to.
"""

import secrets
import ssl
from collections.abc import Callable
from hashlib import sha256
from socket import create_connection, socket
from typing import Final

# A new key is agreed on for each conversation, so one that is stolen later does not open earlier ones.
_CIPHERS: Final = "ECDHE-PSK-CHACHA20-POLY1305:ECDHE-PSK-AES256-CBC-SHA384"


def call(address: str, port: int, who: str, key: bytes, patience: float) -> ssl.SSLSocket:
    """`who` is what we are called there. Raises OSError when nobody is there, or does not know us."""
    context = _context(ssl.PROTOCOL_TLS_CLIENT)
    context.set_psk_client_callback(lambda hint: (who, _shared(key)))
    line = create_connection((address, port), patience)
    try:
        return context.wrap_socket(line)
    except BaseException:
        line.close()
        raise


def receive(line: socket, find_key: Callable[[str], bytes | None]) -> tuple[ssl.SSLSocket, str]:
    """Who it is, once they have shown that they have the key. Raises OSError when they have not."""
    callers: list[str] = []

    def key_of(who: str | None) -> bytes:
        callers.append(who or "")
        # A name nobody has is treated like a wrong key, so nobody can find out which names there are.
        return _shared(find_key(who or "") or secrets.token_bytes(32))

    context = _context(ssl.PROTOCOL_TLS_SERVER)
    context.set_psk_server_callback(key_of)
    secured = context.wrap_socket(line, server_side=True)
    return secured, callers[-1]


def _context(protocol: ssl._SSLMethod) -> ssl.SSLContext:
    context = ssl.SSLContext(protocol)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE  # there are no certificates: the key proves who it is
    context.minimum_version = context.maximum_version = ssl.TLSVersion.TLSv1_2  # the last one that Python can do this with
    context.options |= ssl.OP_NO_TICKET  # who was removed cannot go on where they were
    context.set_ciphers(_CIPHERS)
    return context


def _shared(key: bytes) -> bytes:
    return sha256(b"second-self\0" + key).digest()
