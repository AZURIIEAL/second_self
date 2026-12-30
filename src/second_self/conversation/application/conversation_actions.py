from dataclasses import dataclass

from second_self.conversation.application.use_cases.close_chat import CloseChat
from second_self.conversation.application.use_cases.continue_chat import ContinueChat
from second_self.conversation.application.use_cases.decide_request import DecideRequest
from second_self.conversation.application.use_cases.end_chats import EndChats
from second_self.conversation.application.use_cases.follow_chat import FollowChat
from second_self.conversation.application.use_cases.say_in_chat import SayInChat
from second_self.conversation.application.use_cases.see_chats import SeeChats
from second_self.conversation.application.use_cases.start_chat import StartChat
from second_self.conversation.application.use_cases.stop_chat import StopChat
from second_self.conversation.application.use_cases.switch_mode import SwitchMode


@dataclass(frozen=True, slots=True)
class ConversationActions:
    """Everything that can be done with chats."""

    see: SeeChats
    follow: FollowChat
    start: StartChat
    resume: ContinueChat
    say: SayInChat
    stop: StopChat
    decide: DecideRequest
    switch: SwitchMode
    close: CloseChat
    end: EndChats
