"""Дымовые тесты для декораторов."""

import unittest
from textproc.decorators import count_calls, log_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls_and_wraps(self) -> None:
        @count_calls
        def sample(x: int) -> int:
            """Тестовая функция."""
            return x * 2

        sample(2)
        sample(3)
        self.assertEqual(sample.call_count, 2)  # type: ignore[attr-defined]
        self.assertEqual(sample.__name__, "sample")
        self.assertEqual(sample.__doc__, "Тестовая функция.")

    def test_log_calls_preserves_result(self) -> None:
        @log_calls
        def add(a: int, b: int) -> int:
            return a + b

        self.assertEqual(add(3, 4), 7)

    def test_retry_success_and_fail(self) -> None:
        attempts = 0

        @retry(times=3)
        def flaky() -> str:
            nonlocal attempts
            attempts += 1
            if attempts < 2:
                raise ValueError("Ошибка")
            return "OK"

        self.assertEqual(flaky(), "OK")
        self.assertEqual(attempts, 2)


if __name__ == "__main__":
    unittest.main()
