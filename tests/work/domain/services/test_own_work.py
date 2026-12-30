import unittest
from dataclasses import replace

from second_self.work.domain.services.own_work import at_work_in, done_alone
from tests.work.samples import login, turn


class OwnWorkTest(unittest.TestCase):
    """An agent worked in d:/app from second 60 to 600."""

    def setUp(self) -> None:
        self.busy = replace(login(1), until=600.0)

    def test_what_happened_while_an_agent_worked_there_is_not_the_developers(self) -> None:
        there = at_work_in("d:/app", [self.busy])
        self.assertEqual([done_alone(at, there) for at in (30.0, 60.0, 599.0, 700.0, 900.0)], [True, False, False, False, True])

    def test_an_agent_can_work_in_a_project_it_was_not_started_in(self) -> None:
        visitor = turn(2, "fix the shop", ["d:/shop/pay.py"], project="d:/app")
        rounds = turn(3, "add a licence to all of them", commits=1, project="d:/app")
        self.assertEqual(at_work_in("d:/shop", [self.busy, visitor, rounds]), [visitor, rounds])


if __name__ == "__main__":
    unittest.main()
