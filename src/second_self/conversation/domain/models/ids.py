"""Ids with their own types, so that they cannot be mixed up."""

from typing import NewType

ChatId = NewType("ChatId", str)
SessionId = NewType("SessionId", str)  # what the assistant calls a conversation; it outlives the chat
StepId = NewType("StepId", str)
RequestId = NewType("RequestId", str)
