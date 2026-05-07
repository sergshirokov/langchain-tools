"""Arithmetic calculator tool compatible with OpenAI function calling."""

from __future__ import annotations

import ast
import json
import operator
from typing import Any

_MAX_EXPRESSION_LENGTH = 512

_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def evaluate_expression(expression: str) -> str:
    """Parse and evaluate a safe arithmetic expression (+ - * / ** parentheses, decimals).

    Returns a short user-facing string (number or error). Does not use ``eval``.
    """

    raw = expression.strip()
    if not raw:
        return "Error: empty expression."
    if len(raw) > _MAX_EXPRESSION_LENGTH:
        return "Error: expression too long."

    try:
        tree = ast.parse(raw, mode="eval")
        value = _eval_node(tree)
    except SyntaxError:
        return "Error: invalid syntax."
    except ZeroDivisionError:
        return "Error: division by zero."
    except ValueError as e:
        return f"Error: {e}"

    # Prefer exact-ish display for integers
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return repr(value)


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        val = node.value
        if isinstance(val, bool):
            raise ValueError("booleans are not allowed in expressions")
        if isinstance(val, int):
            return float(val)
        if isinstance(val, float):
            return val
        raise ValueError("only numeric literals are allowed")
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return float(_UNARY[type(node.op)](_eval_node(node.operand)))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        out = _BINOPS[type(node.op)](left, right)
        return float(out)
    raise ValueError("unsupported syntax (only basic arithmetic)")


TOOL_NAME = "calculate"

OPENAI_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": (
            "Evaluate an arithmetic expression. Use this for numeric calculations "
            "instead of doing math yourself. Allowed: numbers, +, -, *, /, **, parentheses."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": 'Arithmetic expression, e.g. "847 * 12.5 - 319".',
                },
            },
            "required": ["expression"],
        },
    },
}


def dispatch_calculator(arguments_json: str) -> str:
    """Execute tool from JSON arguments string (OpenAI ``function.arguments``)."""

    try:
        args = json.loads(arguments_json or "{}")
    except json.JSONDecodeError:
        return "Error: invalid tool arguments JSON."
    expr = args.get("expression", "")
    if not isinstance(expr, str):
        return "Error: expression must be a string."
    return evaluate_expression(expr)
