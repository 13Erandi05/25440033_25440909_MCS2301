"""Recursive-descent parser for the group's MiniLang variant.

Variant digits: d1=3, d2=9.
- ^ is left-associative (d1 is odd).
- Construct A: xor, between or and and, left-associative.
- Construct B: <= and !=, at comparison precedence, non-associative.
"""
from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Node, Not, Num, Var
from .errors import ParseError
from .lexer import Token, tokenize


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    def parse_program(self) -> Node:
        node = self.parse_expr()
        self.expect("EOF")
        return node

    # Lowest precedence: let and if are expression forms.
    def parse_expr(self) -> Node:
        if self.check("KEYWORD", "let"):
            return self.parse_let()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        return self.parse_or()

    def parse_let(self) -> Node:
        self.expect("KEYWORD", "let")
        if self.match("KEYWORD", "fun"):
            name = self.expect("IDENT").value
            self.expect("OP", "(")
            param = self.expect("IDENT").value
            self.expect("OP", ")")
            self.expect("OP", "=")
            body = self.parse_expr()
            self.expect("KEYWORD", "in")
            rest = self.parse_expr()
            return FunDef(name, param, body, rest)

        name = self.expect("IDENT").value
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        body = self.parse_expr()
        return Let(name, value, body)

    def parse_if(self) -> Node:
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        else_branch = self.parse_expr()
        return If(cond, then_branch, else_branch)

    # or < xor < and < not < comparison < +,- < *,/ < ^
    def parse_or(self) -> Node:
        node = self.parse_xor()
        while self.match("KEYWORD", "or"):
            node = BinOp("or", node, self.parse_xor())
        return node

    def parse_xor(self) -> Node:
        node = self.parse_and()
        while self.match("KEYWORD", "xor"):
            node = BinOp("xor", node, self.parse_and())
        return node

    def parse_and(self) -> Node:
        node = self.parse_not()
        while self.match("KEYWORD", "and"):
            node = BinOp("and", node, self.parse_not())
        return node

    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_comparison()

    def parse_comparison(self) -> Node:
        node = self.parse_additive()
        comparisons = {"<", "<=", "==", "!="}
        if self.peek().kind == "OP" and self.peek().value in comparisons:
            op = self.advance().value
            right = self.parse_additive()
            node = BinOp(op, node, right)
            # Comparisons are non-associative: a second comparison at this
            # level is rejected unless the user adds explicit parentheses.
            if self.peek().kind == "OP" and self.peek().value in comparisons:
                tok = self.peek()
                raise ParseError(tok.line, tok.col,
                                 "parenthesised expression (comparisons are non-associative)")
        return node

    def parse_additive(self) -> Node:
        node = self.parse_multiplicative()
        while self.peek().kind == "OP" and self.peek().value in {"+", "-"}:
            op = self.advance().value
            node = BinOp(op, node, self.parse_multiplicative())
        return node

    def parse_multiplicative(self) -> Node:
        node = self.parse_power()
        while self.peek().kind == "OP" and self.peek().value in {"*", "/"}:
            op = self.advance().value
            node = BinOp(op, node, self.parse_power())
        return node

    # d1=3 is odd, therefore ^ is left-associative.
    def parse_power(self) -> Node:
        node = self.parse_primary()
        while self.match("OP", "^"):
            node = BinOp("^", node, self.parse_primary())
        return node

    def parse_primary(self) -> Node:
        if self.check("INT"):
            return Num(int(self.advance().value))
        if self.match("KEYWORD", "true"):
            return Bool(True)
        if self.match("KEYWORD", "false"):
            return Bool(False)
        if self.check("IDENT"):
            name = self.advance().value
            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(name, arg)
            return Var(name)
        if self.match("OP", "("):
            node = self.parse_expr()
            self.expect("OP", ")")
            return node
        tok = self.peek()
        raise ParseError(tok.line, tok.col, "expression")


def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
