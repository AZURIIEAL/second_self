"""Connect everything. This is the only place that knows which real parts are used."""

import io
import os
import sqlite3
import sys
import time
import webbrowser
from collections.abc import Collection, Iterator, Sequence
from contextlib import AbstractContextManager, closing, contextmanager, suppress
from functools import cache, lru_cache, partial
from pathlib import Path
from platform import node

from second_self.character.application.character_actions import CharacterActions
from second_self.character.application.use_cases.confirm_trait import ConfirmTrait
from second_self.character.application.use_cases.correct_trait import CorrectTrait
from second_self.character.application.use_cases.know_developer import KnowDeveloper
from second_self.character.application.use_cases.note_trait import NoteTrait
from second_self.character.application.use_cases.reject_trait import RejectTrait
from second_self.character.infrastructure.sqlite.trait_repository import SqliteTraitRepository
from second_self.conversation.application.chat_maker import ChatMaker
from second_self.conversation.application.conversation_actions import ConversationActions
from second_self.conversation.application.open_chats import OpenChats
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
from second_self.conversation.domain.ports.assistant import Assistant
from second_self.conversation.infrastructure.claude_code.claude_code import ClaudeCode
from second_self.conversation.infrastructure.claude_code.environment import fresh_environment
from second_self.conversation.infrastructure.claude_code.program import find_claude
from second_self.conversation.infrastructure.claude_code.transcripts import ClaudeCodeTranscripts
from second_self.conversation.infrastructure.folders_on_disk import FoldersOnDisk
from second_self.interfaces.cli.arguments import parse_arguments
from second_self.interfaces.cli.commands import run
from second_self.interfaces.mcp.introduction import Introduction
from second_self.interfaces.mcp.server import McpServer
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.tools.about_developer import AboutDeveloperTool
from second_self.interfaces.mcp.tools.ask_team import AskTeamTool
from second_self.interfaces.mcp.tools.current_work import CurrentWorkTool
from second_self.interfaces.mcp.tools.note_about_developer import NoteAboutDeveloperTool
from second_self.interfaces.mcp.tools.recall_work import RecallWorkTool
from second_self.interfaces.mcp.tools.search_memory import SearchMemoryTool
from second_self.interfaces.mcp.tools.team import TeamTool
from second_self.interfaces.network.door import Door
from second_self.interfaces.network.doorkeeper import Doorkeeper
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.chat_api import ChatApi
from second_self.interfaces.web.key import keep_key, kept_key, new_key
from second_self.interfaces.web.server import WebServer, page_address
from second_self.interfaces.web.team_api import TeamApi
from second_self.memory.application.memory_actions import MemoryActions
from second_self.memory.application.use_cases.brief_agent import BriefAgent
from second_self.memory.application.use_cases.glance_at_work import GlanceAtWork
from second_self.memory.application.use_cases.recall_work import RecallWork
from second_self.memory.application.use_cases.remember_project import RememberProject
from second_self.memory.application.use_cases.search_memory import SearchMemory
from second_self.team.application.incoming_post import IncomingPost
from second_self.team.application.newcomers import Newcomers
from second_self.team.application.open_work import OpenWork
from second_self.team.application.own_greeting import OwnGreeting
from second_self.team.application.post_office import PostOffice
from second_self.team.application.shared_projects import SharedProjects
from second_self.team.application.team_actions import TeamActions
from second_self.team.application.under_way import UnderWay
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
from second_self.team.domain.ports.answerer import Answerer
from second_self.team.infrastructure.claude_code.account import account_address
from second_self.team.infrastructure.claude_code.claude_answerer import ClaudeAnswerer
from second_self.team.infrastructure.discretion import discreet
from second_self.team.infrastructure.network.addresses import listening_address, own_address
from second_self.team.infrastructure.network.colleagues import NetworkColleagues
from second_self.team.infrastructure.network.secure_line import receive
from second_self.team.infrastructure.network.showing import NetworkShowing
from second_self.team.infrastructure.sqlite.access_repository import SqliteAccessRepository
from second_self.team.infrastructure.sqlite.group_repository import SqliteGroupRepository
from second_self.team.infrastructure.sqlite.invitation_repository import SqliteInvitationRepository
from second_self.team.infrastructure.sqlite.log import SqliteLog
from second_self.team.infrastructure.sqlite.member_repository import SqliteMemberRepository
from second_self.team.infrastructure.sqlite.post_box import SqlitePostBox
from second_self.team.infrastructure.sqlite.visit_repository import SqliteVisitRepository
from second_self.team.infrastructure.throwaway_folders import ThrowawayFolders, is_throwaway
from second_self.work.application.kept_picture import KeptPicture
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.catch_up import CatchUp
from second_self.work.application.use_cases.copy_project import CopyProject
from second_self.work.application.use_cases.find_said import FindSaid
from second_self.work.application.use_cases.find_today import FindToday
from second_self.work.application.use_cases.finish_thread import FinishThread
from second_self.work.application.use_cases.list_projects import ListProjects
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.merge_threads import MergeThreads
from second_self.work.application.use_cases.move_message import MoveMessage
from second_self.work.application.use_cases.notice_saves import NoticeSaves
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
from second_self.work.application.work_actions import WorkActions
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.claude_code.history_reader import ClaudeCodeHistory
from second_self.work.infrastructure.claude_code.running_agents import ClaudeCodeAgents
from second_self.work.infrastructure.git.command import ask_git
from second_self.work.infrastructure.git.commit_log import GitCommitLog
from second_self.work.infrastructure.git.committed_code import GitCommittedCode
from second_self.work.infrastructure.git.working_trees import GitWorkingTrees
from second_self.work.infrastructure.redaction import redact_and_count
from second_self.work.infrastructure.sqlite.bookmarks import SqliteBookmarks
from second_self.work.infrastructure.sqlite.correction_repository import SqliteCorrectionRepository
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.mark_repository import SqliteMarkRepository
from second_self.work.infrastructure.sqlite.project_move_repository import SqliteProjectMoveRepository
from second_self.work.infrastructure.sqlite.revisit_repository import SqliteRevisitRepository
from second_self.work.infrastructure.sqlite.save_point_repository import SqliteSavePointRepository
from second_self.work.infrastructure.sqlite.settled_repository import SqliteSettledRepository
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository


def data_folder() -> Path:
    return Path(os.environ.get("SECOND_SELF_HOME") or Path(__file__).resolve().parents[2] / "data")


def database_file() -> Path:
    return data_folder() / "second-self.db"


def usual_history() -> Path:
    return Path.home() / ".claude" / "projects"


@contextmanager
def open_work(history: Path | None = None) -> Iterator[WorkActions]:
    with closing(connect(database_file())) as database:
        yield following(database, history)


def following(database: sqlite3.Connection, history: Path | None = None, kept: KeptPicture | None = None) -> WorkActions:
    """`history` is where Claude Code keeps its sessions, if that is not the usual place."""
    history = history or usual_history()
    turns = SqliteTurnRepository(database)
    corrections = SqliteCorrectionRepository(database)
    marks = SqliteMarkRepository(database)
    moves = SqliteProjectMoveRepository(database)
    revisits = SqliteRevisitRepository(database)
    saves = SqliteSavePointRepository(database)
    settled = SqliteSettledRepository(database)
    pictures = PictureReader(turns, corrections, marks, moves, revisits, saves, kept)
    watcher = ClaudeCodeAgents(Path.home() / ".claude" / "sessions", history, ignore=is_throwaway)
    trees = GitWorkingTrees()
    sync = SyncHistory(ClaudeCodeHistory(history, SqliteBookmarks(database)), turns)
    return WorkActions(
        sync=sync,
        catch_up=CatchUp(sync, NoticeSaves(pictures, trees, saves, time.time)),
        see_current=SeeCurrentWork(pictures),
        see_agents=SeeAgents(watcher, pictures),
        see_running=SeeRunningSessions(watcher),
        see_sessions=SeeSessions(pictures),
        see_open=SeeOpenEnds(pictures, trees, watcher, settled),
        see_own_commits=SeeOwnCommits(pictures, GitCommitLog()),
        see_ties=SeeTies(pictures),
        settle=SettleQuestion(pictures, settled),
        list_projects=ListProjects(turns, moves),
        list_threads=ListThreads(pictures),
        read_threads=ReadThreads(pictures),
        read_project=ReadProject(pictures),
        read_part=ReadPart(pictures),
        show=ShowThread(pictures),
        pin=PinThread(pictures, marks),
        rename=RenameThread(pictures, marks),
        finish=FinishThread(pictures, marks, time.time),
        move_message=MoveMessage(pictures, corrections, time.time),
        merge=MergeThreads(pictures, corrections, time.time),
        relocate=RelocateProject(moves),
        revisit=RevisitThread(pictures, revisits, time.time),
        find_said=FindSaid(turns),
        find_today=FindToday(moves),
        copy=CopyProject(GitCommittedCode()),
    )


def remembering(work: WorkActions) -> MemoryActions:
    return MemoryActions(
        brief=BriefAgent(
            work.catch_up, work.see_current, work.list_threads, work.show, work.see_open, work.see_own_commits
        ),
        glance=GlanceAtWork(
            work.catch_up, work.see_current, work.list_threads, work.show, work.see_open, work.see_own_commits
        ),
        search=SearchMemory(work.sync, work.read_threads),
        recall=RecallWork(work.sync, work.show, work.revisit),
        remember_project=RememberProject(work.sync, work.read_project),
    )


def knowing(database: sqlite3.Connection, work: WorkActions) -> CharacterActions:
    traits = SqliteTraitRepository(database)
    return CharacterActions(
        know=KnowDeveloper(traits),
        note=NoteTrait(work.sync, work.find_said, traits),
        confirm=ConfirmTrait(traits),
        correct=CorrectTrait(traits),
        reject=RejectTrait(traits),
    )


def talking(work: WorkActions, history: Path | None = None, assistant: Assistant | None = None) -> ConversationActions:
    chats, folders = OpenChats(), FoldersOnDisk()
    maker = ChatMaker(chats, assistant or ClaudeCode(find_claude), work.see_running.execute, time.time)
    return ConversationActions(
        see=SeeChats(chats),
        follow=FollowChat(chats),
        start=StartChat(maker, folders, chats),
        resume=ContinueChat(maker, folders, chats, ClaudeCodeTranscripts(history or usual_history())),
        say=SayInChat(chats),
        stop=StopChat(chats),
        decide=DecideRequest(chats),
        switch=SwitchMode(chats),
        close=CloseChat(chats),
        end=EndChats(chats),
    )


def with_others(
    database: sqlite3.Connection,
    work: WorkActions,
    memory: MemoryActions,
    under_way: UnderWay,
    port: int = 0,
    answerer: Answerer | None = None,
) -> TeamActions:
    """`under_way` is shared by everybody who can stop an answer. `port` is for a group that begins now."""
    clock, clean, scratch = time.time, redact_and_count, ThrowawayFolders()
    group, members = SqliteGroupRepository(database), SqliteMemberRepository(database)
    invitations, box, log = SqliteInvitationRepository(database), SqlitePostBox(database), SqliteLog(database)
    projects = SharedProjects(SqliteAccessRepository(database), work.list_projects, work.find_today, normalise_path(str(Path.home())))
    visits = SqliteVisitRepository(database)
    open_work = OpenWork(projects, work.sync, work.read_part, work.see_agents, told_discreetly)
    greeting, post = OwnGreeting(projects, node()), PostOffice(box, log, projects)
    newcomers, colleagues = Newcomers(members, clock), NetworkColleagues()
    incoming = IncomingPost(members, newcomers, log, clean, clock)
    keep_in_touch = KeepInTouch(group, members, greeting, colleagues, incoming, clock)
    answerer = answerer or ClaudeAnswerer(find_claude, partial(fresh_environment, os.environ), own_addresses)
    return TeamActions(
        see=SeeTeam(group, members, invitations, projects, log, visits, clock, _own_name),
        read_log=ReadLog(log, clock),
        lock=LockProject(projects, log, under_way, clock),
        start=StartGroup(group, log, clock, port),
        join=JoinGroup(group, newcomers, greeting, colleagues, log, clock, port),
        leave=LeaveGroup(group, members, invitations, box, colleagues, log, under_way, clock),
        invite=InviteSomebody(group, invitations, log, clock, own_address),
        judge=JudgeMember(members, box, colleagues, log, under_way, clock),
        rules=ChangeRules(group, log, under_way, clock),
        share_chats=ShareChats(group, log, clock),
        preview=PreviewWork(group, open_work),
        look=LookAtColleague(members, NetworkShowing()),
        stop=StopAnswer(under_way),
        decide=DecideAnswer(group, members, log, post, clean),
        colleagues=SeeColleagues(group, members, log, keep_in_touch, clock),
        ask=AskColleague(group, members, colleagues, log, clean, clock),
        find_key=FindKey(members, invitations, clock),
        welcome=WelcomeNewcomer(group, members, invitations, newcomers, greeting, post, log, clock),
        greeting=ReceiveGreeting(group, members, greeting, post, box, log, under_way, clock),
        answer=AnswerQuestion(
            group, members, projects, log, under_way, memory.remember_project, work.copy, scratch, answerer,
            clean, clock,
        ),
        show=ShowWork(group, members, visits, open_work, clock),
        keep_in_touch=keep_in_touch,
        tidy_up=TidyUp(log, under_way, scratch, clock),
    )  # fmt: skip


@contextmanager
def open_team(
    under_way: UnderWay,
    history: Path | None = None,
    port: int = 0,
    answerer: Answerer | None = None,
    kept: KeptPicture | None = None,
) -> Iterator[TeamActions]:
    """With a connection of its own, so that one that takes long keeps nobody waiting."""
    with closing(connect(database_file())) as database:
        work = following(database, history, kept)
        yield with_others(database, work, remembering(work), under_way, port, answerer)


def _own_name() -> str:
    return (ask_git(Path.home(), "config", "--global", "user.name") or "").strip()


def own_addresses() -> Collection[str]:
    in_git = (ask_git(Path.home(), "config", "--global", "user.email") or "").strip()
    return {in_git, account_address(Path.home() / ".claude.json")}


@lru_cache(maxsize=10_000)  # somebody who looks around gets the same names again every few seconds
def told_discreetly(text: str, hidden: frozenset[str]) -> str:
    return discreet(text, hidden, known_addresses)


@cache
def known_addresses() -> Collection[str]:
    """Somebody who looks around asks again and again, and the addresses hardly ever change."""
    return own_addresses()


def agent_server(memory: MemoryActions, character: CharacterActions, team: TeamActions) -> McpServer:
    folder = str(Path.cwd())
    tools: list[Tool] = [
        CurrentWorkTool(memory.brief, character.know, folder),
        SearchMemoryTool(memory.search),
        RecallWorkTool(memory.recall),
        AboutDeveloperTool(character.know),
        NoteAboutDeveloperTool(character.note),
    ]
    if team.see.execute().group:  # every session pays for each tool, so nobody gets one that is of no use
        tools += [TeamTool(team.colleagues), AskTeamTool(team.ask)]
    introduction = Introduction(character.know, memory.glance, team.colleagues, folder)
    return McpServer(tools, introduce=introduction.text)


def show_page(api: Api, chats: ConversationActions, history: Path | None, port: int, team_port: int, quietly: bool) -> None:
    """Serve the page until it is stopped."""
    file, under_way, kept = data_folder() / "page-key.json", UnderWay(), KeptPicture()

    def team() -> AbstractContextManager[TeamActions]:
        return open_team(under_way, history, team_port, kept=kept)

    doorkeeper = Doorkeeper(team, lambda door_port: Door(listening_address(), door_port, receive, team))
    try:
        server = WebServer(api, ChatApi(chats), TeamApi(team, doorkeeper), port, new_key())
    except OSError:
        key = kept_key(file, port)
        if key is None:
            raise SystemExit(f"Port {port} is taken by another program. Use --port to choose another one.") from None
        print(f"It is running already, at {page_address(port, key)}")
        if not quietly:
            webbrowser.open(page_address(port, key))
        return
    keep_key(file, server.server_port, server.key)
    with server:
        print(f"Second Self is at {server.url}  (Ctrl+C to stop)", flush=True)
        if not quietly:
            webbrowser.open(server.url)
        doorkeeper.begin()
        try:
            with suppress(KeyboardInterrupt):
                server.serve_forever()
        finally:
            under_way.stop_all()
            doorkeeper.end()
            chats.end.execute()


def main(argv: Sequence[str] | None = None) -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    typed = parse_arguments(argv)
    with closing(connect(database_file(), any_thread=typed.command == "ui")) as database:
        work = following(database, typed.source)
        memory, character = remembering(work), knowing(database, work)
        if typed.command == "mcp":
            team = with_others(database, work, memory, UnderWay())
            agent_server(memory, character, team).serve(sys.stdin.buffer, sys.stdout.buffer)
        elif typed.command == "ui":
            api, chats = Api(work, memory, character), talking(work, typed.source)
            show_page(api, chats, typed.source, typed.port, typed.team_port, typed.quietly)
        else:
            run(typed, work, memory, character)
