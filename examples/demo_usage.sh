#!/usr/bin/env bash
# Примеры запуска CLI-утилиты textproc-cli

# 1. Просмотр справки
python main.py --help

# 2. Обработка текста конвейером с подробным выводом
python main.py -i data/input.txt -o data/output.txt --mode process --replace плохой отличный --min-length 4 --prefix ">> " -v

# 3. Анализ текста с сохранением истории операций
python main.py -i data/input.txt --mode analyze --replace сор порядок

# 4. Получение сводной статистики по тексту
python main.py -i data/input.txt --mode stats
