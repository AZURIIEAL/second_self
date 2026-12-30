"""Connect everything. This is the only place that knows which real parts are used."""

import io
import os
import sqlite3
import sys
import time
import webbrowser
from collections.abc import Iterator, Sequence
from contextlib import closing, contextmanager, suppress
from pathlib import Path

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
from second_self.conversation.infrastructure.claude_code.program import find_claude
from second_self.conversation.infrastructure.claude_code.transcripts import ClaudeCodeTranscripts
from second_self.conversation.infrastructure.folders_on_disk import FoldersOnDisk
from second_self.interfaces.cli.arguments import parse_arguments
from second_self.interfaces.cli.commands import run
from second_self.interfaces.mcp.introduction import Introduction
from second_self.interfaces.mcp.server import McpServer
from second_self.interfaces.mcp.tools.about_developer import AboutDeveloperTool
from second_self.interfaces.mcp.tools.current_work import CurrentWorkTool
from second_self.interfaces.mcp.tools.note_about_developer import NoteAboutDeveloperTool
from second_self.interfaces.mcp.tools.recall_work import RecallWorkTool
from second_self.interfaces.mcp.tools.search_memory import SearchMemoryTool
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.chat_api import ChatApi
from second_self.interfaces.web.key import keep_key, kept_key, new_key
from second_self.interfaces.web.server import WebServer, page_address
from second_self.memory.application.memory_actions import MemoryActions
from second_self.memory.application.use_cases.brief_agent import BriefAgent
from second_self.memory.application.use_cases.glance_at_work import GlanceAtWork
from second_self.memory.application.use_cases.recall_work import RecallWork
from second_self.memory.application.use_cases.search_memory import SearchMemory
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.catch_up import CatchUp
from second_self.work.application.use_cases.find_said import FindSaid
from second_self.work.application.use_cases.finish_thread import FinishThread
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.merge_threads import MergeThreads
from second_self.work.application.use_cases.move_message import MoveMessage
from second_self.work.application.use_cases.notice_saves import NoticeSaves
from second_self.work.application.use_cases.pin_thread import PinThread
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
from second_self.work.infrastructure.claude_code.history_reader import ClaudeCodeHistory
from second_self.work.infrastructure.claude_code.running_agents import ClaudeCodeAgents
from second_self.work.infrastructure.git.commit_log import GitCommitLog
from second_self.work.infrastructure.git.working_trees import GitWorkingTrees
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


def following(database: sqlite3.Connection, history: Path | None = None) -> WorkActions:
    """`history` is where Claude Code keeps its sessions, if that is not the usual place."""
    history = history or usual_history()
    turns = SqliteTurnRepository(database)
    corrections = SqliteCorrectionRepository(database)
    marks = SqliteMarkRepository(database)
    moves = SqliteProjectMoveRepository(database)
    revisits = SqliteRevisitRepository(database)
    saves = SqliteSavePointRepository(database)
    settled = SqliteSettledRepository(database)
    pictures = PictureReader(turns, corrections, marks, moves, revisits, saves)
    watcher = ClaudeCodeAgents(Path.home() / ".claude" / "sessions", history)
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
        list_threads=ListThreads(pictures),
        read_threads=ReadThreads(pictures),
        show=ShowThread(pictures),
        pin=PinThread(pictures, marks),
        rename=RenameThread(pictures, marks),
        finish=FinishThread(pictures, marks, time.time),
        move_message=MoveMessage(pictures, corrections, time.time),
        merge=MergeThreads(pictures, corrections, time.time),
        relocate=RelocateProject(moves),
        revisit=RevisitThread(pictures, revisits, time.time),
        find_said=FindSaid(turns),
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


def agent_server(memory: MemoryActions, character: CharacterActions) -> McpServer:
    folder = str(Path.cwd())
    return McpServer(
        [
            CurrentWorkTool(memory.brief, character.know, folder),
            SearchMemoryTool(memory.search),
            RecallWorkTool(memory.recall),
            AboutDeveloperTool(character.know),
            NoteAboutDeveloperTool(character.note),
        ],
        introduce=Introduction(character.know, memory.glance, folder).text,
    )


def show_page(api: Api, chats: ConversationActions, port: int, quietly: bool) -> None:
    """Serve the page until it is stopped."""
    file = data_folder() / "page-key.json"
    try:
        server = WebServer(api, ChatApi(chats), port, new_key())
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
        try:
            with suppress(KeyboardInterrupt):
                server.serve_forever()
        finally:
            chats.end.execute()


def main(argv: Sequence[str] | None = None) -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    typed = parse_arguments(argv)
    with closing(connect(database_file(), any_thread=typed.command == "ui")) as database:
        work = following(database, typed.source)
        memory, character = remembering(work), knowing(database, work)
        if typed.command == "mcp":
            agent_server(memory, character).serve(sys.stdin.buffer, sys.stdout.buffer)
        elif typed.command == "ui":
            show_page(Api(work, memory, character), talking(work, typed.source), typed.port, typed.quietly)
        else:
            run(typed, work, memory, character)
