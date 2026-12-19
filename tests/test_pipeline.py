from tasktrackercli import TaskPipeline
from tasktrackercli.factories import (
    create_priority_filter,
    create_status_filter
)


def test_process(sample_tasks):
    pipeline = TaskPipeline([
        create_priority_filter(4),
        create_status_filter("open")
    ])

    assert pipeline.process(sample_tasks) == [
        sample_tasks[0],
        sample_tasks[3]
    ]


def test_len():
    pipeline = TaskPipeline([
        create_priority_filter(4),
        create_status_filter("open")
    ])

    assert len(pipeline) == 2


def test_iter():
    filters = [
        create_priority_filter(4),
        create_status_filter("open")
    ]

    pipeline = TaskPipeline(filters)

    assert list(pipeline) == filters


def test_process_order(sample_tasks):
    def take_first(tasks):
        return tasks[:1]

    pipeline = TaskPipeline([
        create_status_filter("done"),
        take_first
    ])

    assert pipeline.process(sample_tasks) == [sample_tasks[2]]