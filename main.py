"""Точка входа CLI-утилиты textproc для обработки и анализа текстовых данных."""

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable, List

# Добавляем src в sys.path, чтобы утилита запускалась из корня без установки пакета
ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from textproc import TextAnalyzer, TextProcessor, __version__  # noqa: E402
from textproc.factories import (  # noqa: E402
    create_prefix_adder,
    create_replacer,
    create_word_filter,
)

LOG_PATH = ROOT_DIR / "data" / "app.log"


def write_log(level: str, message: str) -> None:
    """Дописывает событие в журнал data/app.log с временной меткой."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] [{level}] {message}\n"
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(log_line)


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="textproc-cli",
        description="CLI-утилита для фильтрации, преобразования и анализа текстовых файлов.",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Путь к входному текстовому файлу (.txt).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("data/output.txt"),
        help="Путь к выходному файлу (по умолчанию: data/output.txt).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process (конвейер), analyze (анализатор), stats (статистика).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод промежуточных шагов в консоль.",
    )
    parser.add_argument(
        "--replace",
        nargs=2,
        metavar=("OLD", "NEW"),
        type=str,
        default=None,
        help="Заменить все вхождения подстроки OLD на NEW.",
    )
    parser.add_argument(
        "--prefix",
        type=str,
        default=None,
        help="Добавить указанный префикс в начало каждой строки.",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=None,
        help="Удалить из текста все слова короче указанной длины.",
    )
    return parser.parse_args()


def load_data(file_path: Path) -> str:
    """Надёжно читает текст из файла с проверкой ошибок."""
    if not file_path.exists():
        raise FileNotFoundError(f"Входной файл не найден: {file_path}")
    if file_path.is_dir():
        raise IsADirectoryError(f"Указанный путь является папкой, а не файлом: {file_path}")

    content = file_path.read_text(encoding="utf-8")
    write_log("INFO", f"Загружен файл: {file_path} ({len(content)} символов)")

    if not content.strip():
        msg = f"Предупреждение: входной файл '{file_path}' пустой. Работаем с пустыми данными."
        print(msg)
        write_log("WARNING", msg)

    return content


def save_data(file_path: Path, content: str) -> None:
    """Создаёт целевую директорию при необходимости и сохраняет текст в файл."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")
    write_log("INFO", f"Результат сохранён в файл: {file_path} ({len(content)} символов)")


def build_transformers(args: argparse.Namespace) -> List[Callable[[str], str]]:
    """Собирает список функций-преобразователей из аргументов CLI."""
    transformers: List[Callable[[str], str]] = []

    if args.replace is not None:
        old_val, new_val = args.replace
        transformers.append(create_replacer(old_val, new_val))
    if args.min_length is not None:
        transformers.append(create_word_filter(args.min_length))
    if args.prefix is not None:
        transformers.append(create_prefix_adder(args.prefix))

    return transformers


def mode_process(text: str, args: argparse.Namespace) -> str:
    """Режим process: прогоняет текст через конвейер TextProcessor."""
    transformers = build_transformers(args)
    if not transformers:
        msg = "Предупреждение: фильтры не заданы — возвращаю исходные данные без изменений."
        print(msg)
        write_log("WARNING", msg)
        return text

    processor = TextProcessor(transformers)
    current = text
    for step in processor:
        step_name = getattr(step, "__name__", "unknown")
        current = step(current)
        write_log("INFO", f"Применён фильтр [{step_name}], объём текста: {len(current)} символов")
        if args.verbose:
            print(f"[VERBOSE] Шаг [{step_name}] -> {len(current)} символов:\n{current}\n" + "-" * 30)

    return current


def mode_analyze(text: str, args: argparse.Namespace) -> str:
    """Режим analyze: применяет преобразователи через TextAnalyzer и выводит историю."""
    transformers = build_transformers(args)
    analyzer = TextAnalyzer(text)

    if not transformers:
        msg = "Предупреждение: фильтры не заданы для анализатора."
        print(msg)
        write_log("WARNING", msg)
    else:
        for step in transformers:
            analyzer(step)
            step_name = getattr(step, "__name__", "unknown")
            write_log("INFO", f"Анализатор применил [{step_name}], длина: {len(analyzer)}")
            if args.verbose:
                print(f"[VERBOSE] Применено: {step_name} | Текущая длина: {len(analyzer)}")

    report = (
        f"=== Отчёт TextAnalyzer ===\n"
        f"Итоговая длина текста: {len(analyzer)} символов\n"
        f"Превью (первые 50 символов): {analyzer}\n"
        f"История операций: {analyzer.history()}\n"
        f"==========================\n"
        f"{analyzer.data}"
    )
    print(f"История операций: {analyzer.history()}")
    print(f"Итоговый размер: {len(analyzer)} символов")
    return report


def mode_stats(text: str, args: argparse.Namespace) -> str:
    """Режим stats: собирает сводную статистику по текстовым данным."""
    analyzer = TextAnalyzer(text)
    lines = text.splitlines()
    words = text.split()
    unique_words = {word.strip(".,!?:;\"'()").lower() for word in words if word.strip(".,!?:;\"'()")}
    avg_word_len = sum(len(w) for w in words) / len(words) if words else 0.0

    stats_report = (
        f"=== Статистика текста ===\n"
        f"Всего символов (len): {len(analyzer)}\n"
        f"Количество строк: {len(lines)}\n"
        f"Количество слов: {len(words)}\n"
        f"Уникальных слов: {len(unique_words)}\n"
        f"Средняя длина слова: {avg_word_len:.2f} симв.\n"
    )
    print(stats_report.strip())
    write_log("INFO", f"Собрана статистика: символов={len(analyzer)}, слов={len(words)}")
    if args.verbose:
        print(f"[VERBOSE] Первые 50 символов текста: {analyzer}")

    return stats_report


def main() -> int:
    """Главная функция управления выполнением CLI-утилиты."""
    args = parse_args()
    write_log("INFO", f"Запуск textproc-cli v{__version__}")
    write_log(
        "INFO",
        f"Аргументы: input={args.input}, output={args.output}, mode={args.mode}, "
        f"verbose={args.verbose}, replace={args.replace}, prefix={args.prefix}, "
        f"min_length={args.min_length}",
    )

    try:
        text = load_data(args.input)
    except (FileNotFoundError, IsADirectoryError, PermissionError, UnicodeDecodeError) as exc:
        err_msg = f"Ошибка чтения файла: {exc}"
        print(err_msg, file=sys.stderr)
        write_log("ERROR", err_msg)
        return 1

    if args.mode == "process":
        result = mode_process(text, args)
    elif args.mode == "analyze":
        result = mode_analyze(text, args)
    else:
        result = mode_stats(text, args)

    try:
        save_data(args.output, result)
    except (PermissionError, OSError) as exc:
        err_msg = f"Ошибка записи выходного файла '{args.output}': {exc}"
        print(err_msg, file=sys.stderr)
        write_log("ERROR", err_msg)
        return 2

    print(f"Готово! Результат сохранён в '{args.output}'.")
    write_log("INFO", "Успешное завершение работы (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
