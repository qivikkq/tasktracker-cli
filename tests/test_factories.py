import pytest

from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline
)


@pytest.mark.parametrize("threshold, expected", [
    (2, ["A", "B", "C", "D"]),
    (4, ["A", "C", "D"]),
    (5, ["A", "D"]),
    (6, [])
])
def test_priority_filter(sample_tasks, threshold, expected):
    result = create_priority_filter(threshold)(sample_tasks)
    assert [task["title"] for task in result] == expected


def test_status_filter(sample_tasks):
    result = create_status_filter("open")(sample_tasks)
    assert result == [
        sample_tasks[0],
        sample_tasks[1],
        sample_tasks[3]
    ]


def test_deadline_filter(sample_tasks):
    result = create_deadline_filter(3)(sample_tasks)
    assert result == sample_tasks[:3]


def test_empty_input():
    assert create_priority_filter(4)([]) == []


def test_priority_filters_independent(sample_tasks):
    f1 = create_priority_filter(2)
    f2 = create_priority_filter(5)

    assert f1(sample_tasks) == sample_tasks
    assert f2(sample_tasks) == [
        sample_tasks[0],
        sample_tasks[3]
    ]


def test_pipeline(sample_tasks):
    f = create_pipeline([
        create_priority_filter(4),
        create_status_filter("open"),
        create_deadline_filter(3)
    ])

    assert f(sample_tasks) == [sample_tasks[0]]


def test_pipeline_order(sample_tasks):
    def take_first(tasks):
        return tasks[:1]

    f = create_pipeline([
        create_status_filter("done"),
        take_first
    ])

    assert f(sample_tasks) == [sample_tasks[2]]