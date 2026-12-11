"""Тесты значений языка: числа, строки, словари, вложенность."""

import pytest

from errors import ConfigError
from translator import translate


def test_number():
    """Целое число становится числом JSON."""
    assert translate("port := 8080;") == {"port": 8080}


@pytest.mark.parametrize("text, expected", [
    ("a := +5;", 5),
    ("a := -5;", -5),
    ("a := 0;", 0),
])
def test_number_signs(text, expected):
    """Число может быть со знаком."""
    assert translate(text) == {"a": expected}


def test_string():
    """Строка q(...) становится строкой JSON без обрамления."""
    assert translate("name := q(web server);") == {
        "name": "web server"}


def test_empty_string():
    """Пустая строка допустима."""
    assert translate("name := q();") == {"name": ""}


def test_dictionary():
    """Словарь становится объектом JSON."""
    text = "cfg := ([ host : q(localhost), port : 80 ]);"
    assert translate(text) == {
        "cfg": {"host": "localhost", "port": 80}}


def test_empty_dictionary():
    """Пустой словарь допустим."""
    assert translate("cfg := ([ ]);") == {"cfg": {}}


def test_trailing_comma():
    """Запятая после последней пары допустима."""
    assert translate("cfg := ([ a : 1, ]);") == {"cfg": {"a": 1}}


def test_nested_dictionaries():
    """Словари вкладываются друг в друга."""
    text = """
    cfg := ([
      outer : ([
        middle : ([ inner : q(deep) ])
      ])
    ]);
    """
    assert translate(text) == {
        "cfg": {"outer": {"middle": {"inner": "deep"}}}}


def test_several_declarations():
    """Объявлений может быть несколько, порядок сохраняется."""
    assert list(translate("a := 1;\nb := 2;\nc := 3;")) == [
        "a", "b", "c"]


def test_empty_document():
    """Пустой текст даёт пустой результат."""
    assert translate("") == {}
    assert translate("   \n  ") == {}


@pytest.mark.parametrize("text", [
    "a := ;",
    "a := 1",
    "1a := 1;",
    "a := ([ 1 : 2 ]);",
    "a := ([ b : 1 );",
    "a := q(bad;",
])
def test_syntax_errors(text):
    """Нарушение синтаксиса -- ошибка с позицией."""
    with pytest.raises(ConfigError, match="синтаксическая ошибка"):
        translate(text)


def test_duplicate_declaration():
    """Повторное объявление константы -- ошибка."""
    with pytest.raises(ConfigError, match="уже объявлена"):
        translate("a := 1;\na := 2;")


def test_duplicate_key_in_dictionary():
    """Повтор имени внутри словаря -- ошибка."""
    with pytest.raises(ConfigError, match="повторяется"):
        translate("cfg := ([ a : 1, a : 2 ]);")
