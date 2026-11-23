"""Дымовые тесты для класса TextAnalyzer."""

import unittest
from textproc.analyzers import TextAnalyzer
from textproc.factories import create_replacer, create_word_filter


class TestAnalyzer(unittest.TestCase):
    def test_call_and_history(self) -> None:
        analyzer = TextAnalyzer("плохой кот спит")
        analyzer(create_replacer("плохой", "добрый"))
        analyzer(create_word_filter(5))

        self.assertEqual(str(analyzer), "добрый")
        self.assertEqual(len(analyzer), 6)
        self.assertEqual(
            analyzer.history(),
            ["replacer(плохой -> добрый)", "word_filter(min_len=5)"],
        )

    def test_str_truncates_to_50_chars(self) -> None:
        long_text = "А" * 100
        analyzer = TextAnalyzer(long_text)
        self.assertEqual(len(str(analyzer)), 50)


if __name__ == "__main__":
    unittest.main()
