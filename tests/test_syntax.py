"""Тесты грамматики и синтаксического разбора."""

import pytest

from errors import ConfigError
from syntax import parse


def kinds(tree):
    """Список видов узлов верхнего уровня."""
    return [node.data for node in tree.children]


def test_declaration_parsed():
    """Объявление константы разбирается в узел declaration."""
    tree = parse("port := 8080;")
    assert kinds(tree) == ["declaration"]


def test_all_value_kinds():
    """Разбираются число, строка, словарь и выражение."""
    text = ("a := 1;\nb := q(text);\n"
            "c := ([ x : 1 ]);\nd := @{a 1 +};")
    values = [node.children[1].data for node in parse(text).children]
    assert values == ["number", "string", "dictionary", "expression"]


def test_nested_dictionary_parsed():
    """Словарь внутри словаря разбирается."""
    tree = parse("a := ([ b : ([ c : 1 ]) ]);")
    inner = tree.children[0].children[1].children[0].children[1]
    assert inner.data == "dictionary"


def test_empty_document():
    """Пустой текст даёт дерево без объявлений."""
    assert parse("   \n ").children == []


@pytest.mark.parametrize("text", [
    "a := 1",
    "a = 1;",
    "a := ;",
    "9bad := 1;",
    "a := ([ b 1 ]);",
    "a := @{1 2;",
])
def test_errors_report_position(text):
    """Синтаксическая ошибка сообщает строку и столбец."""
    with pytest.raises(ConfigError, match="строка"):
        parse(text)
