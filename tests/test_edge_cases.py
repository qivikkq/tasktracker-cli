import json
import pytest

from main import load_data, validate_data
from tasktrackercli import TaskBoard, TaskPipeline
from tasktrackercli.factories import create_priority_filter


def test_empty_pipeline_input():
    pipeline = TaskPipeline([create_priority_filter(4)])

    assert pipeline.process([]) == []


def test_empty_board_statistics():
    board = TaskBoard([])

    assert board.statistics() == {
        "total": 0,
        "open": 0,
        "done": 0,
        "average_priority": None,
        "overdue": 0
    }


def test_single_task(sample_tasks):
    tasks = [sample_tasks[0]]

    assert create_priority_filter(5)(tasks) == tasks


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path / "missing.json")


def test_missing_key():
    tasks = [
        {"title": "A", "status": "open", "days_left": 2}
    ]

    with pytest.raises(ValueError, match="приоритет"):
        validate_data(tasks)


def test_invalid_json(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text("{invalid}", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_data(path)