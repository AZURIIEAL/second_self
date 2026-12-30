from enum import Enum


class StepState(Enum):
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    STOPPED = "stopped"  # nobody knows how it would have ended
