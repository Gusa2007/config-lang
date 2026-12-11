"""Синтаксический разбор входного текста с помощью Lark.

Грамматика языка описана в файле ``grammar.lark``. Разбор выполняет
специализированный инструмент -- библиотека Lark; собственного
разбора текста в проекте нет.
"""

import os

from lark import Lark, UnexpectedInput

from errors import ConfigError

GRAMMAR_FILE = "grammar.lark"
START_RULE = "start"
PARSER_KIND = "lalr"


def grammar_path():
    """Путь к файлу грамматики рядом с исходным кодом."""
    return os.path.join(os.path.dirname(__file__), GRAMMAR_FILE)


def build_parser():
    """Создать разборщик по грамматике языка."""
    with open(grammar_path(), encoding="utf-8") as file:
        grammar = file.read()
    return Lark(grammar, start=START_RULE, parser=PARSER_KIND)


PARSER = build_parser()


def parse(text):
    """Разобрать текст конфигурации и вернуть дерево разбора."""
    try:
        return PARSER.parse(text)
    except UnexpectedInput as exc:
        raise ConfigError(
            f"синтаксическая ошибка, строка {exc.line}, "
            f"столбец {exc.column}") from exc
