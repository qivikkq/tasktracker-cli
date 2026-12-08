import unittest
from tasktrackercli.decorators import log_calls, count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def greet():
            return "Hello"

        greet()
        greet()
        greet()

        self.assertEqual(greet.call_count, 3)

    def test_log_calls(self):
        @log_calls
        def add(a, b):
            return a + b

        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add.__name__, "add")

    def test_retry(self):
        calls = {"n": 0}

        @retry(times=3)
        def always_fail():
            calls["n"] += 1
            raise ValueError("Ошибка")

        with self.assertRaises(ValueError):
            always_fail()

        self.assertEqual(calls["n"], 3)