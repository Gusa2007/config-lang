"""CLI: текст конфигурации со стандартного ввода -> JSON в файл."""

import argparse
import os
import sys

from errors import ConfigError
from translator import convert

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def parse_args(argv=None):
    """Разобрать аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="config-lang",
        description="Конвертер учебного конфигурационного языка "
                    "в JSON. Входной текст читается со стандартного "
                    "ввода.")
    parser.add_argument(
        "-o", "--output", required=True, metavar="PATH",
        help="путь к файлу, в который записывается JSON")
    return parser.parse_args(argv)


def write_output(path, text):
    """Записать результат в файл, создав каталог при нужде."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding=ENCODING) as file:
        file.write(text + "\n")


def main(argv=None, stream=None):
    """Прочитать текст, преобразовать его и записать JSON."""
    args = parse_args(argv)
    source = (stream or sys.stdin).read()
    try:
        text = convert(source)
        write_output(args.output, text)
    except ConfigError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as exc:
        print(f"Ошибка записи файла: {exc}", file=sys.stderr)
        return EXIT_ERROR
    print(text)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
