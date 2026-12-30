from dataclasses import dataclass

from second_self.memory.application.use_cases.brief_agent import BriefAgent
from second_self.memory.application.use_cases.glance_at_work import GlanceAtWork
from second_self.memory.application.use_cases.recall_work import RecallWork
from second_self.memory.application.use_cases.remember_project import RememberProject
from second_self.memory.application.use_cases.search_memory import SearchMemory


@dataclass(frozen=True, slots=True)
class MemoryActions:
    """Everything that can be asked of the memory. Each way in, such as an agent, gets this."""

    brief: BriefAgent
    glance: GlanceAtWork
    search: SearchMemory
    recall: RecallWork
    remember_project: RememberProject
