from __future__ import annotations

import re
from typing import Iterable

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)


_TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)

_ALLOWED_FUNCS = {
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "sqrt": sp.sqrt,
    "log": sp.log,
    "ln": sp.log,
    "exp": sp.exp,
    "abs": sp.Abs,
}

_ALLOWED_CONSTS = {
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
}

_MAX_LEN = 500


class SandboxError(ValueError):
    pass


def _extract_symbol_names(expression: str) -> Iterable[str]:
    tokens = set(re.findall(r"[A-Za-z]+", expression))
    for token in tokens:
        if token in _ALLOWED_FUNCS or token in _ALLOWED_CONSTS:
            continue
        if token.isupper() and len(token) > 1:
            continue
        yield token


def _build_locals(expression: str, extra_symbols: Iterable[str] | None = None) -> dict:
    local_dict: dict[str, object] = {}
    local_dict.update(_ALLOWED_FUNCS)
    local_dict.update(_ALLOWED_CONSTS)
    for name in _extract_symbol_names(expression):
        local_dict[name] = sp.symbols(name)
    if extra_symbols:
        for name in extra_symbols:
            local_dict[name] = sp.symbols(name)
    return local_dict


def parse_expression(expression: str) -> sp.Expr:
    if not expression or not expression.strip():
        raise SandboxError("Expression is empty.")
    if len(expression) > _MAX_LEN:
        raise SandboxError("Expression too long for sandbox.")
    local_dict = _build_locals(expression)
    return parse_expr(expression, local_dict=local_dict, transformations=_TRANSFORMS, evaluate=True)


def parse_equation(equation: str) -> sp.Eq:
    if not equation or not equation.strip():
        raise SandboxError("Equation is empty.")
    if "=" in equation:
        left, right = equation.split("=", 1)
        return sp.Eq(parse_expression(left), parse_expression(right))
    return sp.Eq(parse_expression(equation), 0)


def calculate(expression: str) -> str:
    expr = parse_expression(expression)
    simplified = sp.simplify(expr)
    if not simplified.free_symbols:
        return str(sp.N(simplified))
    return str(simplified)


def simplify_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.simplify(expr))


def solve_equation(equation: str, variable: str = "x") -> list[str]:
    var = sp.symbols(variable)
    eq = parse_equation(equation)
    solutions = sp.solve(eq, var)
    if isinstance(solutions, dict):
        return [f"{key} = {value}" for key, value in solutions.items()]
    return [str(sol) for sol in solutions]


def differentiate_expression(expression: str, variable: str = "x") -> str:
    var = sp.symbols(variable)
    expr = parse_expression(expression)
    return str(sp.diff(expr, var))


def integrate_expression(expression: str, variable: str = "x") -> str:
    var = sp.symbols(variable)
    expr = parse_expression(expression)
    return str(sp.integrate(expr, var))


def factor_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.factor(expr))


def expand_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.expand(expr))
