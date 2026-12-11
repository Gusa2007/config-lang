"""Тесты константных выражений @{...} (постфиксная форма)."""

import pytest

from errors import ConfigError
from translator import translate


def value(text):
    """Вычислить значение единственной константы ``a``."""
    return translate(text)["a"]


def test_single_number():
    """Выражение из одного числа возвращает это число."""
    expected = 42
    assert value(f"a := @{{{expected}}};") == expected


def test_reference():
    """Имя в выражении заменяется значением константы."""
    base = 10
    assert value(f"base := {base};\na := @{{base}};") == base


def test_addition():
    """Постфиксное сложение."""
    total = 2 + 3
    assert value("a := @{2 3 +};") == total


def test_subtraction():
    """Постфиксное вычитание: порядок операндов сохраняется."""
    difference = 10 - 3
    assert value("a := @{10 3 -};") == difference


def test_abs():
    """Функция abs() берёт модуль числа."""
    expected = abs(0 - 7)
    assert value("a := @{0 7 - abs};") == expected


def test_abs_of_positive():
    """abs() от положительного числа не меняет его."""
    expected = abs(7)
    assert value("a := @{7 abs};") == expected


def test_reference_and_operations():
    """Выражение сочетает константы, числа и операции."""
    text = "port := 8080;\na := @{port 80 - 20 +};"
    assert value(text) == 8080 - 80 + 20


def test_nested_in_dictionary():
    """Выражение может стоять значением внутри словаря."""
    text = "n := 5;\ncfg := ([ total : @{n 5 +} ]);"
    assert translate(text) == {"n": 5, "cfg": {"total": 10}}


def test_expression_uses_dictionary_constant():
    """Константа-словарь подставляется как значение целиком."""
    text = "base := ([ a : 1 ]);\ncopy := @{base};"
    assert translate(text)["copy"] == {"a": 1}


def test_expression_uses_string_constant():
    """Константа-строка подставляется как значение."""
    text = "greet := q(hello);\ncopy := @{greet};"
    assert translate(text)["copy"] == "hello"


def test_unknown_constant():
    """Ссылка на необъявленную константу -- ошибка."""
    with pytest.raises(ConfigError, match="не объявлена"):
        translate("a := @{unknown 1 +};")


def test_constant_used_before_declaration():
    """Константу нельзя использовать до объявления."""
    with pytest.raises(ConfigError, match="не объявлена"):
        translate("a := @{b};\nb := 1;")


@pytest.mark.parametrize("text, message", [
    ("a := @{1 +};", "не хватает операндов"),
    ("a := @{+};", "не хватает операндов"),
    ("a := @{abs};", "не хватает операндов"),
    ("a := @{1 2};", "осталось значений"),
])
def test_stack_errors(text, message):
    """Нехватка или избыток операндов -- ошибка."""
    with pytest.raises(ConfigError, match=message):
        translate(text)


def test_operation_on_string():
    """Операция над строкой -- ошибка."""
    text = "s := q(x);\na := @{s 1 +};"
    with pytest.raises(ConfigError, match="ожидается число"):
        translate(text)


def test_abs_on_dictionary():
    """Функция abs() от словаря -- ошибка."""
    text = "d := ([ a : 1 ]);\na := @{d abs};"
    with pytest.raises(ConfigError, match="ожидается число"):
        translate(text)
