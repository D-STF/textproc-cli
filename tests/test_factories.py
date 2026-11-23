"""Дымовые тесты для фабрик-замыканий."""

import unittest
from textproc.factories import (
    create_pipeline,
    create_prefix_adder,
    create_replacer,
    create_word_filter,
)


class TestFactories(unittest.TestCase):
    def test_replacer(self) -> None:
        replacer = create_replacer("старый", "новый")
        self.assertEqual(replacer("Это старый текст"), "Это новый текст")

    def test_prefix_adder(self) -> None:
        adder = create_prefix_adder(">> ")
        self.assertEqual(adder("строка 1\nстрока 2"), ">> строка 1\n>> строка 2")

    def test_word_filter(self) -> None:
        word_filter = create_word_filter(4)
        self.assertEqual(word_filter("Я иду домой сейчас"), "домой сейчас")

    def test_pipeline_closure(self) -> None:
        pipe = create_pipeline([create_replacer("a", "b"), create_prefix_adder("- ")])
        self.assertEqual(pipe("a text"), "- b text")


if __name__ == "__main__":
    unittest.main()
