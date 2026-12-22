"""Разбор конфигурации по грамматике Lark."""

from pathlib import Path

from lark import Lark, UnexpectedInput

GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark.open(
    str(GRAMMAR), parser="lalr", propagate_positions=True
)


def parse(text):
    """Вернуть синтаксическое дерево или указать место ошибки."""
    try:
        return PARSER.parse(text)
    except UnexpectedInput as error:
        position = f"строка {error.line}, столбец {error.column}"
        context = error.get_context(text, span=30).rstrip()
        message = f"Синтаксическая ошибка ({position})\n{context}"
        raise ValueError(message) from error
