"""Ids with their own types, so that a turn can never be passed where a thread is expected."""

from typing import NewType

TurnId = NewType("TurnId", str)
ThreadId = NewType("ThreadId", str)
SessionId = NewType("SessionId", str)
