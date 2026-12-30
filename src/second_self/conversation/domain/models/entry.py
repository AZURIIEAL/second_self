"""Everything that can stand in a conversation, in the order it happened."""

from typing import TypeAlias

from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step

Entry: TypeAlias = Said | Answer | Step | Request | Note
