from enum import Enum


class ChatState(Enum):
    IDLE = "idle"  # it is the developer's turn
    WORKING = "working"
    WAITING = "waiting"  # it cannot go on before the developer decides something
