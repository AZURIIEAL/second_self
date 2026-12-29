"""What can go wrong between an agent and this memory."""

from collections.abc import Mapping
from typing import Final

PARSE_ERROR: Final = -32700
INVALID_REQUEST: Final = -32600
METHOD_NOT_FOUND: Final = -32601
INVALID_PARAMS: Final = -32602
INTERNAL_ERROR: Final = -32603
UNSUPPORTED_VERSION: Final = -32022


class ProtocolError(Exception):
    """The message itself is wrong. The agent's program has to deal with it."""

    def __init__(self, code: int, message: str, data: Mapping[str, object] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.data = data


class ToolRefused(Exception):
    """The question cannot be answered. The agent itself can read why, and try again."""
