"""Разбор учебного языка и вычисление констант варианта 7."""

from pathlib import Path
from typing import TypeAlias

from lark import Lark, Token, Tree, UnexpectedInput

Value: TypeAlias = str | dict[str, "Value"]

PARSER = Lark.open(
    str(Path(__file__).with_name("language.lark")), parser="lalr"
)
STRING_DELIMITER_LENGTH = 2


class ConfigError(ValueError):
    """Ошибка исходной конфигурации с координатами."""


def fail(token: Token, message: str) -> ConfigError:
    """Привязывает сообщение к началу лексемы."""
    return ConfigError(
        f"строка {token.line}, столбец {token.column}: {message}"
    )


def read_bindings(nodes: list[Tree], constants: dict[str, Value],
                  result: dict[str, Value]) -> dict[str, Value]:
    """Вычисляет объявления последовательно или собирает поля словаря."""
    for node in nodes:
        name, expression = node.children
        if name in result:
            raise fail(name, f"повторное имя {name}")
        result[str(name)] = evaluate(expression, constants)
    return result


def evaluate(node: Tree, constants: dict[str, Value]) -> Value:
    """Подставляет константы и сохраняет исходную запись чисел."""
    if node.data == "dictionary":
        return read_bindings(node.children, constants, {})
    token, = node.children
    if node.data == "reference":
        name = token[1:-1]
        if name not in constants:
            raise fail(token, f"неизвестная константа {name}")
        return constants[name]
    if node.data == "string":
        return token[STRING_DELIMITER_LENGTH:-STRING_DELIMITER_LENGTH]
    return str(token)


def translate(source: str) -> Value:
    """Разбирает весь документ и возвращает его итоговое значение."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        raise ConfigError(
            f"строка {error.line}, столбец {error.column}: "
            "синтаксическая ошибка\n" + error.get_context(source).rstrip()
        ) from error
    *definitions, expression = tree.children
    constants: dict[str, Value] = {}
    read_bindings(definitions, constants, constants)
    return evaluate(expression, constants)
