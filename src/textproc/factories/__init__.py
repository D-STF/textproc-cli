"""Подпакет фабрик-замыканий для обработки текста."""

from .transformers import (
    create_pipeline,
    create_prefix_adder,
    create_replacer,
    create_word_filter,
)

__all__ = [
    "create_replacer",
    "create_prefix_adder",
    "create_word_filter",
    "create_pipeline",
]
