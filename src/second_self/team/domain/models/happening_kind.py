from enum import StrEnum


class HappeningKind(StrEnum):
    LOCKED = "locked"
    UNLOCKED = "unlocked"
    STARTED = "started"  # a group
    LEFT = "left"
    RULE = "rule"
    INVITED = "invited"
    TAKEN_BACK = "taken back"
    JOINED = "joined"
    INTRODUCED = "introduced"
    LET_IN = "let in"
    REMOVED = "removed"
    REMOVED_YOU = "removed you"
    CHATS_SHARED = "chats shared"
    CHATS_CLOSED = "chats closed"
