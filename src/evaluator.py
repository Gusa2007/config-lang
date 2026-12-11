"""Преобразование дерева разбора в значения Python.

Число становится int, строка -- str, словарь -- dict.
Объявления обрабатываются по порядку: имя константы и её значение
попадают в итоговый словарь.
"""

from errors import ConfigError

STRING_PREFIX = "q("
STRING_SUFFIX = ")"


def strip_string(token):
    """Убрать обрамление ``q(`` и ``)`` у строкового литерала."""
    return str(token)[len(STRING_PREFIX):-len(STRING_SUFFIX)]


def evaluate_dictionary(node, constants):
    """Вычислить словарь ``([ имя : значение, ... ])``.

    Пустой словарь даёт в дереве разбора одного потомка ``None``,
    поэтому пустые потомки пропускаются.
    """
    result = {}
    for pair in filter(None, node.children):
        name = str(pair.children[0])
        if name in result:
            raise ConfigError(
                f"имя '{name}' повторяется в одном словаре")
        result[name] = evaluate_value(pair.children[1], constants)
    return result


def evaluate_value(node, constants):
    """Вычислить значение любого вида."""
    if node.data == "number":
        return int(node.children[0])
    if node.data == "string":
        return strip_string(node.children[0])
    return evaluate_dictionary(node, constants)


def evaluate(tree):
    """Вычислить все объявления документа и вернуть словарь."""
    constants = {}
    for declaration in tree.children:
        name = str(declaration.children[0])
        if name in constants:
            raise ConfigError(f"константа '{name}' уже объявлена")
        constants[name] = evaluate_value(
            declaration.children[1], constants)
    return constants
