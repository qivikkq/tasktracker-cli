import unittest
from tasktrackercli import TaskBoard
from tasktrackercli.factories import create_priority_filter


class TestTaskBoard(unittest.TestCase):
    def test_len(self):
        tasks = [{"priority": 2}, {"priority": 5}]
        board = TaskBoard(tasks)

        self.assertEqual(len(board), 2)

    def test_call(self):
        tasks = [{"priority": 2}, {"priority": 5}]
        board = TaskBoard(tasks)

        board(create_priority_filter(4))

        self.assertEqual(len(board), 1)
        self.assertEqual(len(tasks), 2)

    def test_history(self):
        tasks = [{"priority": 5}]
        board = TaskBoard(tasks)

        board(create_priority_filter(4))

        self.assertEqual(board.history(), ["priority_filter"])