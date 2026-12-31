from dataclasses import dataclass

from second_self.team.application.use_cases.answer_question import AnswerQuestion
from second_self.team.application.use_cases.ask_colleague import AskColleague
from second_self.team.application.use_cases.change_rules import ChangeRules
from second_self.team.application.use_cases.decide_answer import DecideAnswer
from second_self.team.application.use_cases.find_key import FindKey
from second_self.team.application.use_cases.invite_somebody import InviteSomebody
from second_self.team.application.use_cases.join_group import JoinGroup
from second_self.team.application.use_cases.judge_member import JudgeMember
from second_self.team.application.use_cases.keep_in_touch import KeepInTouch
from second_self.team.application.use_cases.leave_group import LeaveGroup
from second_self.team.application.use_cases.lock_project import LockProject
from second_self.team.application.use_cases.look_at_colleague import LookAtColleague
from second_self.team.application.use_cases.preview_work import PreviewWork
from second_self.team.application.use_cases.read_log import ReadLog
from second_self.team.application.use_cases.receive_greeting import ReceiveGreeting
from second_self.team.application.use_cases.see_colleagues import SeeColleagues
from second_self.team.application.use_cases.see_team import SeeTeam
from second_self.team.application.use_cases.share_chats import ShareChats
from second_self.team.application.use_cases.show_work import ShowWork
from second_self.team.application.use_cases.start_group import StartGroup
from second_self.team.application.use_cases.stop_answer import StopAnswer
from second_self.team.application.use_cases.tidy_up import TidyUp
from second_self.team.application.use_cases.welcome_newcomer import WelcomeNewcomer


@dataclass(frozen=True, slots=True)
class TeamActions:
    """Everything that can be done with others. Each way in gets this."""

    # for the developer
    see: SeeTeam
    read_log: ReadLog
    lock: LockProject
    start: StartGroup
    join: JoinGroup
    leave: LeaveGroup
    invite: InviteSomebody
    judge: JudgeMember
    rules: ChangeRules
    share_chats: ShareChats
    preview: PreviewWork
    look: LookAtColleague
    stop: StopAnswer
    decide: DecideAnswer
    # for the agents of the developer
    colleagues: SeeColleagues
    ask: AskColleague
    # for the others
    find_key: FindKey
    welcome: WelcomeNewcomer
    greeting: ReceiveGreeting
    answer: AnswerQuestion
    show: ShowWork
    # by itself
    keep_in_touch: KeepInTouch
    tidy_up: TidyUp
