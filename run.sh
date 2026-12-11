#!/bin/sh
# Запуск конвертера. Входной текст читается со стандартного ввода.
cd "$(dirname "$0")" || exit 1
PYTHON="${PYTHON:-python3}"
exec "$PYTHON" src/main.py "$@"
