import json
import sys
import logging
import pytest

from main import main


@pytest.fixture
def input_file(tmp_path, sample_tasks):
    path = tmp_path / "input.json"
    path.write_text(
        json.dumps(sample_tasks),
        encoding="utf-8"
    )
    return path


@pytest.fixture
def run_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    logger = logging.getLogger("tasktrackercli")
    old_handlers = list(logger.handlers)
    old_level = logger.level

    def run(*args):
        monkeypatch.setattr(
            sys, "argv",
            ["main.py", *map(str, args)]
        )
        return main()

    yield run

    for handler in logger.handlers[:]:
        if handler not in old_handlers:
            logger.removeHandler(handler)
            handler.close()

    logger.setLevel(old_level)


def test_cli_process(run_cli, input_file, tmp_path, sample_tasks):
    output = tmp_path / "output.json"

    assert run_cli(
        "-i", input_file,
        "-o", output,
        "--min-priority", 4,
        "--status", "open",
        "--days-left", 3
    ) == 0

    result = json.loads(output.read_text(encoding="utf-8"))

    assert result == [sample_tasks[0]]


def test_cli_analyze(run_cli, input_file, capsys):
    assert run_cli(
        "-i", input_file,
        "-m", "analyze",
        "--status", "done"
    ) == 0

    assert "После фильтрации: 1" in capsys.readouterr().out


def test_cli_stats(run_cli, input_file, capsys):
    assert run_cli("-i", input_file, "-m", "stats") == 0

    assert "Всего задач: 4" in capsys.readouterr().out


def test_cli_missing_input(run_cli, tmp_path):
    assert run_cli("-i", tmp_path / "missing.json") == 1


@pytest.mark.parametrize("content", [
    "{invalid}",
    "{}"
])
def test_cli_invalid_input(run_cli, tmp_path, content):
    path = tmp_path / "invalid.json"
    path.write_text(content, encoding="utf-8")

    assert run_cli("-i", path) == 3


def test_cli_invalid_output(run_cli, input_file, tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    assert run_cli("-i", input_file, "-o", output) == 2


@pytest.mark.parametrize("verbose, expected", [
    (False, logging.INFO),
    (True, logging.DEBUG)
])
def test_cli_logging_level(run_cli, input_file, verbose, expected):
    args = ["-i", input_file, "-m", "stats"]

    if verbose:
        args.append("--verbose")

    run_cli(*args)

    logger = logging.getLogger("tasktrackercli")

    assert logger.handlers[-2].level == expected
    assert logger.handlers[-1].level == logging.DEBUG