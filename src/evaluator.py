"""Вычисление значений и констант по дереву разбора.

Обход дерева превращает конструкции языка в значения Python:
число -> int, строка -> str, словарь -> dict. Объявления констант
накапливаются по порядку, поэтому константу можно использовать
только после её объявления.
"""

from errors import ConfigError

STRING_PREFIX = "q("
STRING_SUFFIX = ")"
PLUS = "+"
MINUS = "-"
ABS = "abs"
OPERAND_COUNT = 2
RESULT_COUNT = 1


def strip_string(token):
    """Убрать обрамление ``q(`` и ``)`` у строкового литерала."""
    return str(token)[len(STRING_PREFIX):-len(STRING_SUFFIX)]


def check_number(value, where):
    """Проверить, что значение числовое."""
    if not isinstance(value, int):
        raise ConfigError(
            f"{where}: ожидается число, получено {value!r}")
    return value


def lookup(name, constants):
    """Получить значение ранее объявленной константы."""
    if name not in constants:
        raise ConfigError(f"константа '{name}' не объявлена")
    return constants[name]


def apply_operator(stack, symbol):
    """Применить сложение или вычитание к вершине стека."""
    if len(stack) < OPERAND_COUNT:
        raise ConfigError(
            f"операции '{symbol}' не хватает операндов")
    right = check_number(stack.pop(), f"операция '{symbol}'")
    left = check_number(stack.pop(), f"операция '{symbol}'")
    stack.append(left + right if symbol == PLUS else left - right)


def apply_function(stack, name):
    """Применить функцию abs() к вершине стека."""
    if not stack:
        raise ConfigError(f"функции '{name}' не хватает операндов")
    stack.append(abs(check_number(stack.pop(), f"функция '{name}'")))


def evaluate_expression(node, constants):
    """Вычислить постфиксное выражение ``@{ ... }``."""
    stack = []
    for item in node.children:
        kind = item.data
        token = item.children[0]
        if kind == "number":
            stack.append(int(token))
        elif kind == "reference":
            stack.append(lookup(str(token), constants))
        elif kind == "operator":
            apply_operator(stack, str(token))
        else:
            apply_function(stack, str(token))
    if len(stack) != RESULT_COUNT:
        raise ConfigError(
            "в выражении осталось значений: "
            f"{len(stack)}, ожидается {RESULT_COUNT}")
    return stack[0]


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
    if node.data == "dictionary":
        return evaluate_dictionary(node, constants)
    return evaluate_expression(node, constants)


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
