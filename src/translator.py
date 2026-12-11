"""Преобразование текста конфигурации в JSON."""

import json

from evaluator import evaluate
from syntax import parse

INDENT = 2


def translate(text):
    """Преобразовать текст конфигурации в словарь значений."""
    return evaluate(parse(text))


def to_json(data):
    """Представить словарь значений в виде текста JSON."""
    return json.dumps(data, ensure_ascii=False, indent=INDENT)


def convert(text):
    """Преобразовать текст конфигурации сразу в текст JSON."""
    return to_json(translate(text))
