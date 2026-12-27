"""Interpreter for MiniLang (Task 4).

Static scope uses lexical closures. Dynamic scope evaluates a function body
in the caller's environment. The language's function definitions are
non-recursive.
"""
from dataclasses import dataclass
from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node, Not, Num, Var
from .errors import RuntimeErrorML

@dataclass
class FunctionValue:
    name: str
    param: str
    body: Node
    defining_env: dict | None = None


def _truncating_division(left: int, right: int) -> int:
    if right == 0:
        raise RuntimeErrorML("division by zero")
    quotient = abs(left) // abs(right)
    return -quotient if (left < 0) != (right < 0) else quotient


def evaluate(node: Node, env: dict, scope: str):
    """Evaluate an AST node under an environment and scope discipline."""
    if scope not in {"static", "dynamic"}:
        raise RuntimeErrorML(f"unknown scope '{scope}'")

    if isinstance(node, Num):
        return node.value

    if isinstance(node, Bool):
        return node.value

    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"unbound variable '{node.name}'")
        value = env[node.name]
        if isinstance(value, FunctionValue):
            raise RuntimeErrorML(f"function '{node.name}' used as a value")
        return value

    if isinstance(node, BinOp):
        op = node.op

        # Boolean operators short-circuit where applicable.
        if op == "and":
            left = evaluate(node.left, env, scope)
            return bool(left) and bool(evaluate(node.right, env, scope))
        if op == "or":
            left = evaluate(node.left, env, scope)
            return bool(left) or bool(evaluate(node.right, env, scope))

        left = evaluate(node.left, env, scope)
        right = evaluate(node.right, env, scope)

        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            return _truncating_division(left, right)
        if op == "^":
            if right < 0:
                raise RuntimeErrorML("negative exponent")
            return left ** right
        if op == "%":
            if right == 0:
                raise RuntimeErrorML("modulo by zero")
            return left % right
        if op == "<":
            return left < right
        if op == "<=":
            return left <= right
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == "xor":
            return bool(left) != bool(right)
        raise RuntimeErrorML(f"unknown binary operator '{op}'")

    if isinstance(node, Not):
        return not evaluate(node.expr, env, scope)

    if isinstance(node, Neg):
        return -evaluate(node.expr, env, scope)

    if isinstance(node, Max):
        return max(evaluate(node.left, env, scope),
                   evaluate(node.right, env, scope))

    if isinstance(node, Let):
        value = evaluate(node.value, env, scope)
        extended = dict(env)
        extended[node.name] = value
        return evaluate(node.body, extended, scope)

    if isinstance(node, If):
        condition = evaluate(node.cond, env, scope)
        if condition:
            return evaluate(node.then_branch, env, scope)
        return evaluate(node.else_branch, env, scope)

    if isinstance(node, FunDef):
        # The function name is not inserted into its own defining environment:
        # this enforces the language's non-recursive function definition rule.
        captured = dict(env) if scope == "static" else None
        function = FunctionValue(node.name, node.param, node.body, captured)
        extended = dict(env)
        extended[node.name] = function
        return evaluate(node.rest, extended, scope)

    if isinstance(node, Call):
        if node.name not in env:
            raise RuntimeErrorML(f"undefined function '{node.name}'")
        function = env[node.name]
        if not isinstance(function, FunctionValue):
            raise RuntimeErrorML(f"'{node.name}' is not a function")
        argument = evaluate(node.arg, env, scope)
        call_env = (dict(function.defining_env)
                    if scope == "static" else dict(env))
        call_env[function.param] = argument
        return evaluate(function.body, call_env, scope)

    raise RuntimeErrorML(f"unsupported AST node '{type(node).__name__}'")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
