"""Turn domain models into the plain values that leave the application."""

from second_self.conversation.application.dto.chat_entry import ChatEntry
from second_self.conversation.application.dto.chat_news import ChatNews
from second_self.conversation.application.dto.chat_option import ChatOption
from second_self.conversation.application.dto.chat_question import ChatQuestion
from second_self.conversation.application.dto.chat_summary import ChatSummary
from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.chat import Chat
from second_self.conversation.domain.models.diff import Diff
from second_self.conversation.domain.models.entry import Entry
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step

_NO_DIFF = Diff((), 0, 0)


def summarise_chat(chat: Chat) -> ChatSummary:
    return ChatSummary(chat.id, chat.name, chat.folder, chat.mode.value, chat.state.value, chat.session, chat.last_at)


def news_of(chat: Chat, since: int) -> ChatNews:
    entries = tuple(_entry(number, entry) for number, entry in chat.news_since(since))
    return ChatNews(summarise_chat(chat), chat.version, entries)


def _entry(number: int, entry: Entry) -> ChatEntry:
    match entry:
        case Said():
            return ChatEntry(number, "said", entry.text)
        case Answer():
            return ChatEntry(number, "answer", entry.text)
        case Note():
            return ChatEntry(number, "note", entry.text)
        case Step():
            diff = entry.diff or _NO_DIFF
            return ChatEntry(
                number, "step", title=entry.title, detail=entry.detail, lines=diff.lines, added=diff.added,
                removed=diff.removed, output=entry.output, state=entry.state.value,
            )  # fmt: skip
        case Request():
            diff = entry.diff or _NO_DIFF
            return ChatEntry(
                number, "request", entry.plan, title=entry.title, detail=entry.detail, lines=diff.lines,
                added=diff.added, removed=diff.removed, state=entry.verdict.value, request=entry.id,
                questions=tuple(map(_question, entry.questions)), can_remember=entry.can_remember,
            )  # fmt: skip


def _question(question: Question) -> ChatQuestion:
    options = tuple(ChatOption(option.label, option.about) for option in question.options)
    return ChatQuestion(question.text, options, question.several, question.picked)
