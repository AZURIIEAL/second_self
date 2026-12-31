"""Ids with their own types, so that they cannot be mixed up."""

from typing import NewType

QuestionId = NewType("QuestionId", str)
MemberId = NewType("MemberId", str)  # names a pair, so it is the same on both computers
LetterId = NewType("LetterId", str)
VisitId = NewType("VisitId", str)
