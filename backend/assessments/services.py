import ast
import operator
import random
from typing import Any

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

SAFE_UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class UnsafeExpressionError(ValueError):
    pass


def evaluate_expression(expression: str, variables: dict[str, Any]) -> float:
    tree = ast.parse(expression, mode="eval")

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in variables:
                raise UnsafeExpressionError(f"Unknown variable: {node.id}")
            return float(variables[node.id])
        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise UnsafeExpressionError("Operator not allowed")
            return SAFE_OPERATORS[op_type](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in SAFE_UNARY:
                raise UnsafeExpressionError("Unary operator not allowed")
            return SAFE_UNARY[op_type](_eval(node.operand))
        raise UnsafeExpressionError("Invalid expression")

    return _eval(tree)


def sample_variables(variable_definitions: dict[str, dict[str, Any]]) -> dict[str, Any]:
    sampled: dict[str, Any] = {}
    for key, spec in variable_definitions.items():
        min_value = int(spec.get("min", 0))
        max_value = int(spec.get("max", 10))
        sampled[key] = random.randint(min_value, max_value)
    return sampled
