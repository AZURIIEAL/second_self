"""Turn what somebody else shows of their work into the plain values that leave the application."""

from second_self.team.application.dto.agent_seen import AgentSeen
from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.decision_seen import DecisionSeen
from second_self.team.application.dto.file_seen import FileSeen
from second_self.team.application.dto.map_seen import MapSeen
from second_self.team.application.dto.message_seen import MessageSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.dto.tie_seen import TieSeen
from second_self.team.application.dto.work_seen import WorkSeen
from second_self.team.domain.models.shown_agent import ShownAgent
from second_self.team.domain.models.shown_chat import ShownChat
from second_self.team.domain.models.shown_map import ShownMap
from second_self.team.domain.models.shown_message import ShownMessage
from second_self.team.domain.models.shown_work import ShownWork
from second_self.team.domain.models.sight import Sight


def sight_seen(sight: Sight) -> SightSeen:
    return SightSeen(sight.chats, tuple(map(_agent, sight.agents)), _map(sight.map) if sight.map else None)


def chat_seen(chat: ShownChat) -> ChatSeen:
    return ChatSeen(_work(chat.work), tuple(map(_message, chat.messages)))


def _map(shown: ShownMap) -> MapSeen:
    return MapSeen(
        mark=shown.mark,
        works=tuple(map(_work, shown.works)),
        ties=tuple(TieSeen(tie.one, tie.other, tie.strength, tie.files) for tie in shown.ties),
        files=tuple(FileSeen(file.path, file.works) for file in shown.files),
    )


def _work(work: ShownWork) -> WorkSeen:
    return WorkSeen(
        id=work.id,
        name=work.name,
        project=work.project,
        layer=work.layer,
        messages=work.messages,
        last_at=work.last_at,
        quiet_for=work.quiet_for,
        unfinished=work.unfinished,
    )


def _agent(agent: ShownAgent) -> AgentSeen:
    return AgentSeen(
        project=agent.project,
        working=agent.working,
        since=agent.since,
        work=agent.work,
        work_name=agent.work_name,
        asked=agent.asked,
        doing=agent.doing,
        helpers=agent.helpers,
    )


def _message(message: ShownMessage) -> MessageSeen:
    return MessageSeen(
        id=message.id,
        at=message.at,
        asked=message.asked,
        outcome=message.outcome,
        changed=message.changed,
        decisions=tuple(DecisionSeen(d.question, d.picked, d.turned_down) for d in message.decisions),
    )
