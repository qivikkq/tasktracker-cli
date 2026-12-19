import logging
import pytest

from tasktrackercli.decorators import log_calls, count_calls, retry


def test_log_calls_returns_result():
    @log_calls
    def add(a, b):
        return a + b

    assert add(2, 3) == 5


def test_log_calls_writes_log(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="tasktrackercli"):
        add(2, b=3)

    assert "Вызов 'add'" in caplog.text
    assert "Результат: 5" in caplog.text


def test_count_calls():
    @count_calls
    def greet():
        return "Hello"

    greet()
    greet()
    greet()

    assert greet.call_count == 3


def test_count_calls_independent():
    @count_calls
    def first():
        pass

    @count_calls
    def second():
        pass

    first()
    first()
    second()

    assert first.call_count == 2
    assert second.call_count == 1


def test_retry_succeeds_after_failures():
    calls = 0

    @retry(times=3)
    def unstable():
        nonlocal calls
        calls += 1

        if calls < 3:
            raise ValueError("Ошибка")

        return "Успех"

    assert unstable() == "Успех"
    assert calls == 3


def test_retry_raises_after_all_attempts():
    calls = 0

    @retry(times=3)
    def always_fail():
        nonlocal calls
        calls += 1
        raise ValueError("Ошибка")

    with pytest.raises(ValueError, match="Ошибка"):
        always_fail()

    assert calls == 3


@pytest.mark.parametrize("decorator", [
    log_calls,
    count_calls,
    retry(times=3)
])
def test_preserves_metadata(decorator):
    @decorator
    def greet():
        """Приветствие."""
        return "Hello"

    assert greet.__name__ == "greet"
    assert greet.__doc__ == "Приветствие."