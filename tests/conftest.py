import pytest


@pytest.fixture
def sample_tasks():
    return [
        {"title": "A", "priority": 5, "status": "open", "days_left": 2},
        {"title": "B", "priority": 2, "status": "open", "days_left": 1},
        {"title": "C", "priority": 4, "status": "done", "days_left": 3},
        {"title": "D", "priority": 5, "status": "open", "days_left": 7}
    ]

