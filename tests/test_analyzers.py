from tasktrackercli import TaskBoard
from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter
)


def test_len(sample_tasks):
    board = TaskBoard(sample_tasks)
    assert len(board) == 4


def test_call(sample_tasks):
    board = TaskBoard(sample_tasks)
    board(create_priority_filter(4))

    assert len(board) == 3


def test_original_tasks_unchanged(sample_tasks):
    board = TaskBoard(sample_tasks)
    board(create_priority_filter(4))

    assert len(sample_tasks) == 4


def test_history(sample_tasks):
    board = TaskBoard(sample_tasks)
    board(create_priority_filter(4))
    board(create_status_filter("open"))

    assert board.history() == [
        "priority_filter",
        "status_filter"
    ]


def test_str(sample_tasks):
    board = TaskBoard(sample_tasks)

    assert str(board) == "A, B, C"


def test_statistics(sample_tasks):
    sample_tasks[0]["days_left"] = 0
    board = TaskBoard(sample_tasks)

    assert board.statistics() == {
        "total": 4,
        "open": 3,
        "done": 1,
        "average_priority": 4.0,
        "overdue": 1
    }