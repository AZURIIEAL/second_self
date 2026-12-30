"""Recognise files that are made to hold keys, by their name alone."""

import re
from typing import Final

_KEYS: Final = re.compile(r"\.(?:pem|key|pfx|p12|p8|jks|keystore|kdbx?|ppk|asc|gpg|tfstate|tfvars|ovpn)(?:\.\w+)?$")
_NAMES: Final = re.compile(
    r"^(?:\.env.*|.*\.env|id_(?:rsa|dsa|ecdsa|ed25519).*|\.npmrc|\.pypirc|\.netrc|_netrc|\.htpasswd|\.git-credentials|\.pgpass"
    r"|.*(?:secret|credential|password)s?\.(?:json|ya?ml|toml|ini|txt|cfg|conf|properties|xml)|service-?account.*\.json)$"
)
_EXAMPLE: Final = re.compile(r"\.(?:example|sample|template|dist)$")


def is_secret_file(path: str) -> bool:
    name = path.rsplit("/", 1)[-1].lower()
    return bool(_NAMES.match(name) or _KEYS.search(name)) and not _EXAMPLE.search(name)
