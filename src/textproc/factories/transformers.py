"""Фабрики параметризованных преобразователей текста (замыкания)."""

from typing import Callable, Iterable


def create_replacer(old: str, new: str) -> Callable[[str], str]:
    """Возвращает функцию, заменяющую все вхождения old на new в тексте."""
    def replacer(text: str) -> str:
        return text.replace(old, new)

    replacer.__name__ = f"replacer({old} -> {new})"
    return replacer


def create_prefix_adder(prefix: str) -> Callable[[str], str]:
    """Возвращает функцию, добавляющую prefix в начало каждой строки текста."""
    def prefix_adder(text: str) -> str:
        if not text:
            return ""
        lines = text.splitlines()
        result = "\n".join(prefix + line for line in lines)
        if text.endswith("\n"):
            result += "\n"
        return result

    prefix_adder.__name__ = f"prefix_adder({prefix})"
    return prefix_adder


def create_word_filter(min_length: int) -> Callable[[str], str]:
    """Возвращает функцию, удаляющую из текста все слова короче min_length."""
    def word_filter(text: str) -> str:
        lines = text.splitlines()
        result_lines = []
        for line in lines:
            words = line.split()
            filtered_words = [word for word in words if len(word) >= min_length]
            result_lines.append(" ".join(filtered_words))
        result = "\n".join(result_lines)
        if text.endswith("\n"):
            result += "\n"
        return result

    word_filter.__name__ = f"word_filter(min_len={min_length})"
    return word_filter



def create_pipeline(funcs: Iterable[Callable[[str], str]]) -> Callable[[str], str]:
    """Возвращает функцию, применяющую список преобразователей последовательно."""
    def pipeline(text: str) -> str:
        current_text = text
        for func in funcs:
            current_text = func(current_text)
        return current_text

    pipeline.__name__ = "pipeline"
    return pipeline
