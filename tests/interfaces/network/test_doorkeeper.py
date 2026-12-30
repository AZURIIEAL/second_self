import socket
import unittest
from collections.abc import Callable
from time import monotonic, sleep

from second_self.interfaces.network.door import Door
from second_self.interfaces.network.doorkeeper import Doorkeeper
from second_self.team.infrastructure.network.secure_line import receive
from tests.team.computer import HERE, Computer, join, on_this_computer, start_group


def is_open(port: int) -> bool:
    try:
        socket.create_connection((HERE, port), 1).close()
    except OSError:
        return False
    return True


class DoorkeeperTest(unittest.TestCase):
    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self)
        with socket.create_server((HERE, 0)) as free:
            self.port: int = free.getsockname()[1]
        self.abe.port = self.port  # the group will be started at this one
        self.keeper = Doorkeeper(self.abe.team, lambda port: Door(HERE, port, receive, self.abe.team), every=0.05)

    def until(self, true: Callable[[], bool]) -> None:
        end = monotonic() + 8
        while not true():
            self.assertLess(monotonic(), end)
            sleep(0.02)

    def test_there_is_only_a_door_while_there_is_a_group(self) -> None:
        self.addCleanup(self.keeper.end)
        self.keeper.begin()
        sleep(0.3)
        self.assertFalse(is_open(self.port))
        start_group(self.abe)
        self.keeper.nudge()
        self.until(lambda: is_open(self.port))
        with self.abe.team() as team:
            team.leave.execute()
        self.keeper.nudge()
        self.until(lambda: not is_open(self.port))

    def test_it_closes_when_the_program_ends(self) -> None:
        start_group(self.abe)
        self.keeper.begin()
        self.until(lambda: is_open(self.port))
        self.keeper.end()
        self.assertFalse(is_open(self.port))

    def test_a_port_that_is_taken_is_said(self) -> None:
        start_group(self.abe)
        with socket.create_server((HERE, self.port)):
            self.keeper.look_after()
            self.assertIn(f"port {self.port}", self.keeper.problem)
        self.keeper.look_after()
        self.assertEqual(self.keeper.problem, "")
        with self.abe.team() as team:
            team.leave.execute()
        self.keeper.look_after()

    def test_it_keeps_in_touch(self) -> None:
        start_group(self.abe)
        sam = Computer(self)
        self.keeper.look_after()
        join(self.abe, sam, "Sam")
        self.addCleanup(self.keeper._close)
        self.assertFalse(sam.person("Abe").online)
        sam.greet_everybody()
        self.assertTrue(sam.person("Abe").online)
        self.keeper.look_after()
        self.assertTrue(self.abe.person("Sam").online)
