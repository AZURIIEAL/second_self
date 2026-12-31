from dataclasses import dataclass

from second_self.work.application.use_cases.catch_up import CatchUp
from second_self.work.application.use_cases.copy_project import CopyProject
from second_self.work.application.use_cases.find_said import FindSaid
from second_self.work.application.use_cases.find_today import FindToday
from second_self.work.application.use_cases.finish_thread import FinishThread
from second_self.work.application.use_cases.list_projects import ListProjects
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.merge_threads import MergeThreads
from second_self.work.application.use_cases.move_message import MoveMessage
from second_self.work.application.use_cases.pin_thread import PinThread
from second_self.work.application.use_cases.read_part import ReadPart
from second_self.work.application.use_cases.read_project import ReadProject
from second_self.work.application.use_cases.read_threads import ReadThreads
from second_self.work.application.use_cases.relocate_project import RelocateProject
from second_self.work.application.use_cases.rename_thread import RenameThread
from second_self.work.application.use_cases.revisit_thread import RevisitThread
from second_self.work.application.use_cases.see_agents import SeeAgents
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.see_open_ends import SeeOpenEnds
from second_self.work.application.use_cases.see_own_commits import SeeOwnCommits
from second_self.work.application.use_cases.see_running_sessions import SeeRunningSessions
from second_self.work.application.use_cases.see_sessions import SeeSessions
from second_self.work.application.use_cases.see_ties import SeeTies
from second_self.work.application.use_cases.settle_question import SettleQuestion
from second_self.work.application.use_cases.show_thread import ShowThread
from second_self.work.application.use_cases.sync_history import SyncHistory


@dataclass(frozen=True, slots=True)
class WorkActions:
    """Everything that can be asked about work. Each way in, such as the command line, gets this."""

    sync: SyncHistory
    catch_up: CatchUp
    see_current: SeeCurrentWork
    see_agents: SeeAgents
    see_running: SeeRunningSessions
    see_sessions: SeeSessions
    see_open: SeeOpenEnds
    see_own_commits: SeeOwnCommits
    see_ties: SeeTies
    settle: SettleQuestion
    list_projects: ListProjects
    list_threads: ListThreads
    read_threads: ReadThreads
    read_project: ReadProject
    read_part: ReadPart
    show: ShowThread
    pin: PinThread
    rename: RenameThread
    finish: FinishThread
    move_message: MoveMessage
    merge: MergeThreads
    relocate: RelocateProject
    revisit: RevisitThread
    find_said: FindSaid
    find_today: FindToday
    copy: CopyProject
