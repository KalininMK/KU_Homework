"""Вычисление выражений и связывание констант при трансляции."""

import math
import operator

from .parser import parse

OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul}
OCTAL_BASE = 8


def fail(node, reason):
    """Добавить координаты узла к сообщению об ошибке."""
    position = f"строка {node.meta.line}, столбец {node.meta.column}"
    raise ValueError(f"{position}: {reason}")


def number(node, constants):
    """Проверить числовой тип аргумента операции."""
    result = evaluate(node, constants)
    if not isinstance(result, (int, float)):
        fail(node, "ожидалось число")
    return result


def calculate(node, constants):
    """Вычислить бинарную операцию или вещественный квадратный корень."""
    if node.data == "square_root":
        value = number(node.children[0], constants)
        try:
            root = math.sqrt(value)
        except ValueError:
            fail(node, "корень из отрицательного числа")
        return int(root) if root.is_integer() else root

    symbol, left, right = node.children
    result = OPERATIONS[symbol](
        number(left, constants), number(right, constants)
    )
    if isinstance(result, float) and not math.isfinite(result):
        fail(node, "переполнение при вычислении")
    return result


def evaluate(node, constants):
    """Получить значение литерала, ссылки, массива или выражения."""
    children = node.children
    if node.data == "octal":
        return int(children[0], OCTAL_BASE)
    if node.data == "decimal":
        return int(children[0])
    if node.data == "string":
        return children[0][len("q("):-len(")")]
    if node.data == "array":
        return [evaluate(item, constants) for item in children]
    if node.data == "reference":
        name = str(children[0])
        if name not in constants:
            fail(node, f"неизвестная константа {name}")
        return constants[name]
    return calculate(node, constants)


def translate(text):
    """Вернуть пары (имя, значение) в порядке появления в документе."""
    constants = {}
    entries = []
    for node in parse(text).children:
        if node.data == "definition":
            token, expression = node.children
            name = str(token)
            if name in constants:
                fail(node, f"повторное объявление {name}")
            value = evaluate(expression, constants)
            constants[name] = value
            entries.append((name, value))
        else:
            entries.append((None, evaluate(node, constants)))
    return entries
