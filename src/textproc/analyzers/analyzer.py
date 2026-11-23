"""Класс-анализатор текста с приватным состоянием и историей операций."""

from typing import Callable, List


class TextAnalyzer:
    """Хранит текст, применяет к нему преобразователи и ведёт историю."""

    def __init__(self, initial_text: str) -> None:
        self._data: str = initial_text
        self._history: List[str] = []

    def __call__(self, transformer: Callable[[str], str]) -> "TextAnalyzer":
        """Применяет преобразователь к тексту, мутирует объект и пишет в историю."""
        self._data = transformer(self._data)
        transformer_name = getattr(transformer, "__name__", "unknown_transformer")
        self._history.append(transformer_name)
        return self

    def __len__(self) -> int:
        """Возвращает длину текущего текста."""
        return len(self._data)

    def __str__(self) -> str:
        """Возвращает первые 50 символов текста."""
        return self._data[:50]

    def history(self) -> List[str]:
        """Возвращает список имён применённых преобразователей."""
        return list(self._history)

    @property
    def data(self) -> str:
        """Возвращает текущий текст (для режима статистики и сохранения)."""
        return self._data
