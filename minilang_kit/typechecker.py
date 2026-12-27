"""Static type checker for MiniLang (Task 3).

The environment `env` is the inherited attribute (variable name -> type).
The returned type is the synthesised attribute of the expression.
Raise TypeCheckError(message) for type errors.
"""
from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node, Not, Num, Var
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"


def check(node: Node) -> str:
    return type_of(node, {})


def _error(message: str) -> None:
    raise TypeCheckError(message)


def _expect(actual: str, expected: str, context: str) -> None:
    if actual != expected:
        _error(f"{context}: expected {expected}, found {actual}")


def type_of(node: Node, env: dict[str, str]) -> str:
    """Return the type of node under env, without mutating the caller's env."""

    if isinstance(node, Num):
        return INT

    if isinstance(node, Bool):
        return BOOL

    if isinstance(node, Var):
        if node.name not in env:
            _error(f"undeclared variable '{node.name}'")
        typ = env[node.name]
        if typ == FUN:
            _error(f"function '{node.name}' used as a variable")
        return typ

    if isinstance(node, BinOp):
        left_type = type_of(node.left, env)
        right_type = type_of(node.right, env)
        op = node.op

        if op in {"+", "-", "*", "/", "^", "%"}:
            _expect(left_type, INT, f"left operand of '{op}'")
            _expect(right_type, INT, f"right operand of '{op}'")
            return INT

        if op in {"<", "<="}:
            _expect(left_type, INT, f"left operand of '{op}'")
            _expect(right_type, INT, f"right operand of '{op}'")
            return BOOL

        if op == "==":
            _expect(left_type, INT, "left operand of '=='")
            _expect(right_type, INT, "right operand of '=='")
            return BOOL

        if op == "!=":
            if left_type != right_type or left_type not in {INT, BOOL}:
                _error("operands of '!=' must be two integers or two booleans")
            return BOOL

        if op in {"and", "or", "xor"}:
            _expect(left_type, BOOL, f"left operand of '{op}'")
            _expect(right_type, BOOL, f"right operand of '{op}'")
            return BOOL

        _error(f"unknown binary operator '{op}'")

    if isinstance(node, Not):
        _expect(type_of(node.expr, env), BOOL, "operand of 'not'")
        return BOOL

    if isinstance(node, Neg):
        _expect(type_of(node.expr, env), INT, "operand of unary '-'")
        return INT

    if isinstance(node, Max):
        _expect(type_of(node.left, env), INT, "first argument of max")
        _expect(type_of(node.right, env), INT, "second argument of max")
        return INT

    if isinstance(node, Let):
        value_type = type_of(node.value, env)
        extended = dict(env)
        extended[node.name] = value_type
        return type_of(node.body, extended)

    if isinstance(node, If):
        _expect(type_of(node.cond, env), BOOL, "if condition")
        then_type = type_of(node.then_branch, env)
        else_type = type_of(node.else_branch, env)
        if then_type != else_type:
            _error("if branches must have the same type, "
                   f"found {then_type} and {else_type}")
        return then_type

    if isinstance(node, FunDef):
        # MiniLang functions have the fixed type int -> int and are
        # non-recursive: the function name is not in scope in its own body.
        body_env = dict(env)
        body_env[node.param] = INT
        body_type = type_of(node.body, body_env)
        _expect(body_type, INT, f"body of function '{node.name}'")
        rest_env = dict(env)
        rest_env[node.name] = FUN
        return type_of(node.rest, rest_env)

    if isinstance(node, Call):
        if node.name not in env:
            _error(f"undeclared function '{node.name}'")
        if env[node.name] != FUN:
            _error(f"'{node.name}' is not a function")
        _expect(type_of(node.arg, env), INT,
                f"argument to function '{node.name}'")
        return INT

    _error(f"unsupported AST node '{type(node).__name__}'")


