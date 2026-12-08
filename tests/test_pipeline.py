import unittest
from tasktrackercli import TaskPipeline
from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter
)


class TestTaskPipeline(unittest.TestCase):
    def test_process(self):
        tasks = [
            {"priority": 5, "status": "open"},
            {"priority": 2, "status": "open"},
            {"priority": 5, "status": "done"}
        ]

        pipeline = TaskPipeline([
            create_priority_filter(4),
            create_status_filter("open")
        ])

        expected = [{"priority": 5, "status": "open"}]

        self.assertEqual(pipeline.process(tasks), expected)

    def test_len(self):
        pipeline = TaskPipeline([
            create_priority_filter(4),
            create_status_filter("open")
        ])

        self.assertEqual(len(pipeline), 2)

    def test_iter(self):
        filters = [
            create_priority_filter(4),
            create_status_filter("open")
        ]

        pipeline = TaskPipeline(filters)

        self.assertEqual(list(pipeline), filters)