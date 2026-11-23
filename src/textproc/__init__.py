"""textproc — пакет для обработки и анализа текстовых данных."""

__version__ = "1.0.0"

from .analyzers import TextAnalyzer
from .pipeline import TextProcessor

__all__ = ["TextAnalyzer", "TextProcessor", "__version__"]
