"""Тесты для транслятора."""

import pytest
from src.translator import parser, Evaluator, to_toml


def test_number():
    """Тест простого числа."""
    tree = parser.parse("a: 42")
    data = Evaluator().transform(tree)
    assert data == {"a": 42}


def test_array():
    """Тест массива."""
    tree = parser.parse("arr: (list 1 2 3)")
    data = Evaluator().transform(tree)
    assert data == {"arr": [1, 2, 3]}


def test_expression_math():
    """Тест математических выражений."""
    code = "a: 10\nb: $[+ a 5]"
    tree = parser.parse(code)
    data = Evaluator().transform(tree)
    assert data == {"a": 10, "b": 15}


def test_expression_min():
    """Тест функции min."""
    code = "$[min 5 2 8]"
    # Оборачиваем в константу, так как start ждет statement
    code = f"res: {code}"
    tree = parser.parse(code)
    data = Evaluator().transform(tree)
    assert data == {"res": 2}


def test_nested_expressions():
    """Тест вложенных выражений."""
    code = "a: 2\nb: $[ * a 3 ]\nc: $[ + b 10 ]"
    tree = parser.parse(code)
    data = Evaluator().transform(tree)
    assert data == {"a": 2, "b": 6, "c": 16}


def test_comments():
    """Тест игнорирования комментариев."""
    code = "{# Это комментарий #} a: 5"
    tree = parser.parse(code)
    data = Evaluator().transform(tree)
    assert data == {"a": 5}


def test_to_toml():
    """Тест генерации TOML."""
    data = {"a": 1, "arr": [1, 2]}
    assert to_toml(data) == "a = 1\narr = [1, 2]"