import unittest
from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline
)


class TestFactories(unittest.TestCase):
    def test_priority_filter(self):
        tasks = [
            {"priority": 2},
            {"priority": 5},
            {"priority": 4}
        ]

        f = create_priority_filter(4)
        result = f(tasks)

        expected = [
            {"priority": 5},
            {"priority": 4}
        ]
        self.assertEqual(result, expected)

    def test_empty_input(self):
        tasks = []

        f = create_priority_filter(4)
        result = f(tasks)

        expected = []

        self.assertEqual(result, expected)

    def test_all_filtered_out(self):
        tasks = [{"priority": 2}]

        f = create_priority_filter(4)
        result = f(tasks)

        expected = []

        self.assertEqual(result, expected)

    def test_priority_all_passed(self):
        tasks = [
            {"priority": 5},
            {"priority": 4}
        ]

        f = create_priority_filter(4)
        result = f(tasks)

        expected = [
            {"priority": 2},
            {"priority": 1},
            {"priority": 2},
            {"priority": 3}
        ]

    def test_status_filter(self):
        tasks = [
            {"status": "done"},
            {"status": "open"}
        ]

        f = create_status_filter("open")
        result = f(tasks)

        expected = [{"status": "open"}]

        self.assertEqual(result, expected)

    def test_deadline_filter(self):
        tasks = [
            {"days_left": 1},
            {"days_left": 7},
            {"days_left": 3}
        ]

        f = create_deadline_filter(3)
        result = f(tasks)

        expected = [
            {"days_left": 1},
            {"days_left": 3}
        ]

        self.assertEqual(result, expected)

    def test_pipeline(self):
        tasks = [
            {"priority": 5, "status": "open", "days_left": 2},
            {"priority": 2, "status": "open", "days_left": 1},
            {"priority": 4, "status": "done", "days_left": 3},
            {"priority": 5, "status": "open", "days_left": 7}
        ]

        f = create_pipeline([
            create_priority_filter(4),
            create_status_filter("open"),
            create_deadline_filter(3)
        ])

        result = f(tasks)

        expected = [
            {"priority": 5, "status": "open", "days_left": 2}
        ]

        self.assertEqual(result, expected)