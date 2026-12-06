"""Модуль трансляции учебного конфигурационного языка в TOML."""

import argparse
import sys
import os
from lark import Lark, Transformer

# Загружаем грамматику (безопасный путь)
current_dir = os.path.dirname(os.path.abspath(__file__))
grammar_path = os.path.join(current_dir, "grammar.lark")

with open(grammar_path, "r", encoding="utf-8") as f:
    grammar = f.read()

parser = Lark(grammar, parser="lalr", propagate_positions=True)


class Evaluator(Transformer):
    """Класс для вычисления AST и преобразования в словарь."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Преобразует токен числа в целое число."""
        return int(items[0])

    def array(self, items):
        """Возвращает список значений."""
        return list(items)

    def NAME(self, token):
        """Возвращает имя константы как строку."""
        return str(token)

    def prefix_expr(self, items):
        """Вычисляет префиксное выражение."""
        op = str(items[0])
        args = items[1:]

        # Замена имен на их значения из таблицы констант
        evaluated_args = []
        for arg in args:
            if isinstance(arg, str) and arg in self.constants:
                evaluated_args.append(self.constants[arg])
            else:
                evaluated_args.append(arg)

        # Проверка на корректность аргументов
        if op == "min":
            if not evaluated_args:
                raise ValueError("Функция min требует аргументы")
            return min(evaluated_args)

        if len(evaluated_args) != 2:
            raise ValueError(
                f"Операция '{op}' требует ровно 2 аргумента"
            )

        a, b = evaluated_args
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ValueError("Деление на ноль!")
            return a // b
        raise ValueError(f"Неизвестная операция: {op}")

    def const_decl(self, items):
        """Сохраняет константу в таблицу."""
        name = items[0]
        value = items[1]
        self.constants[name] = value
        return {name: value}

    def start(self, items):
        """Возвращает итоговый словарь констант."""
        return self.constants


def to_toml(data, indent=0):
    """Рекурсивно преобразует словарь в строку TOML."""
    lines = []
    for key, value in data.items():
        if isinstance(value, list):
            array_str = ", ".join(str(v) for v in value)
            lines.append(f"{key} = [{array_str}]")
        else:
            lines.append(f"{key} = {value}")
    return "\n".join(lines)


def main():
    """Точка входа в программу."""
    arg_parser = argparse.ArgumentParser(
        description="Транслятор в TOML"
    )
    arg_parser.add_argument(
        "-i", "--input", required=True,
        help="Путь к входному файлу"
    )
    arg_parser.add_argument(
        "-o", "--output", required=True,
        help="Путь к выходному файлу TOML"
    )
    args = arg_parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл {args.input} не найден.", file=sys.stderr)
        sys.exit(1)

    try:
        tree = parser.parse(text)
        evaluator = Evaluator()
        result_data = evaluator.transform(tree)

        toml_text = to_toml(result_data)

        with open(args.output, "w", encoding="utf-8") as f:
            f.write(toml_text)

        print(f"Успешно скомпилировано в {args.output}")

    except Exception as e:
        print(f"Синтаксическая ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()