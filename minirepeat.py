"""A small IMP-style language with a fixed-count repeat statement."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


class LanguageError(Exception):
    """A source program cannot be parsed or executed."""


@dataclass(frozen=True)
class Token:
    text: str
    position: int


TOKEN = re.compile(r"\s+|#[^\n]*|[0-9]+|[A-Za-z_][A-Za-z_0-9]*|:=|<=|>=|==|!=|[{}();+*<>-]")
KEYWORDS = {"if", "else", "while", "repeat", "times"}


def tokenize(source: str) -> list[Token]:
    tokens = []
    position = 0
    while position < len(source):
        match = TOKEN.match(source, position)
        if match is None:
            raise LanguageError(f"Unexpected character {source[position]!r} at position {position + 1}")
        text = match.group()
        if not text.isspace() and not text.startswith("#"):
            tokens.append(Token(text, position + 1))
        position = match.end()
    tokens.append(Token("<end>", len(source) + 1))
    return tokens


@dataclass(frozen=True)
class Number:
    value: int


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class Binary:
    operator: str
    left: "Expression"
    right: "Expression"


Expression = Number | Variable | Binary


@dataclass(frozen=True)
class Assign:
    name: str
    expression: Expression


@dataclass(frozen=True)
class If:
    condition: Binary
    then_body: list["Statement"]
    else_body: list["Statement"]


@dataclass(frozen=True)
class While:
    condition: Binary
    body: list["Statement"]


@dataclass(frozen=True)
class Repeat:
    count: Expression
    body: list["Statement"]


Statement = Assign | If | While | Repeat


class Parser:
    def __init__(self, source: str):
        self.tokens = tokenize(source)
        self.index = 0

    def current(self) -> Token:
        return self.tokens[self.index]

    def accept(self, text: str) -> bool:
        if self.current().text == text:
            self.index += 1
            return True
        return False

    def expect(self, text: str) -> None:
        if not self.accept(text):
            token = self.current()
            raise LanguageError(f"Expected {text!r} at position {token.position}, got {token.text!r}")

    def parse(self) -> list[Statement]:
        statements = self.statements()
        self.expect("<end>")
        return statements

    def statements(self) -> list[Statement]:
        result = []
        while self.current().text not in {"}", "<end>"}:
            result.append(self.statement())
        return result

    def block(self) -> list[Statement]:
        self.expect("{")
        statements = self.statements()
        self.expect("}")
        return statements

    def statement(self) -> Statement:
        if self.accept("if"):
            condition = self.condition()
            then_body = self.block()
            self.expect("else")
            return If(condition, then_body, self.block())
        if self.accept("while"):
            return While(self.condition(), self.block())
        if self.accept("repeat"):
            count = self.expression()
            self.expect("times")
            return Repeat(count, self.block())
        token = self.current()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", token.text) or token.text in KEYWORDS:
            raise LanguageError(f"Expected a statement at position {token.position}, got {token.text!r}")
        self.index += 1
        self.expect(":=")
        expression = self.expression()
        self.expect(";")
        return Assign(token.text, expression)

    def condition(self) -> Binary:
        left = self.expression()
        operator = self.current().text
        if operator not in {"==", "!=", "<", "<=", ">", ">="}:
            raise LanguageError(f"Expected comparison at position {self.current().position}")
        self.index += 1
        return Binary(operator, left, self.expression())

    def expression(self) -> Expression:
        result = self.term()
        while self.current().text in {"+", "-"}:
            operator = self.current().text
            self.index += 1
            result = Binary(operator, result, self.term())
        return result

    def term(self) -> Expression:
        result = self.atom()
        while self.accept("*"):
            result = Binary("*", result, self.atom())
        return result

    def atom(self) -> Expression:
        if self.accept("-"):
            return Binary("-", Number(0), self.atom())
        if self.accept("("):
            expression = self.expression()
            self.expect(")")
            return expression
        token = self.current()
        if re.fullmatch(r"[0-9]+", token.text):
            self.index += 1
            return Number(int(token.text))
        if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", token.text) and token.text not in KEYWORDS:
            self.index += 1
            return Variable(token.text)
        raise LanguageError(f"Expected an expression at position {token.position}, got {token.text!r}")


def evaluate(expression: Expression, state: dict[str, int]) -> int:
    if isinstance(expression, Number):
        return expression.value
    if isinstance(expression, Variable):
        if expression.name not in state:
            raise LanguageError(f"Undefined variable: {expression.name}")
        return state[expression.name]
    left = evaluate(expression.left, state)
    right = evaluate(expression.right, state)
    if expression.operator == "+":
        return left + right
    if expression.operator == "-":
        return left - right
    if expression.operator == "*":
        return left * right
    raise LanguageError(f"Unknown arithmetic operator: {expression.operator}")


def compare(condition: Binary, state: dict[str, int]) -> bool:
    left = evaluate(condition.left, state)
    right = evaluate(condition.right, state)
    if condition.operator == "==":
        return left == right
    if condition.operator == "!=":
        return left != right
    if condition.operator == "<":
        return left < right
    if condition.operator == "<=":
        return left <= right
    if condition.operator == ">":
        return left > right
    if condition.operator == ">=":
        return left >= right
    raise LanguageError(f"Unknown comparison operator: {condition.operator}")


def execute(statements: list[Statement], state: dict[str, int]) -> None:
    for statement in statements:
        if isinstance(statement, Assign):
            state[statement.name] = evaluate(statement.expression, state)
        elif isinstance(statement, If):
            execute(statement.then_body if compare(statement.condition, state) else statement.else_body, state)
        elif isinstance(statement, While):
            while compare(statement.condition, state):
                execute(statement.body, state)
        elif isinstance(statement, Repeat):
            count = evaluate(statement.count, state)
            if count < 0:
                raise LanguageError("Repeat count must be non-negative")
            for _ in range(count):
                execute(statement.body, state)


def run(source: str, inputs: list[int]) -> int:
    if not inputs or any(value < 0 for value in inputs):
        raise LanguageError("Provide at least one non-negative integer input")
    statements = Parser(source).parse()
    state = {f"input{index}": value for index, value in enumerate(inputs)}
    execute(statements, state)
    if "result" not in state:
        raise LanguageError("Program did not assign result")
    return state["result"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a MiniRepeat program.")
    parser.add_argument("program", type=Path, help="path to a source file")
    parser.add_argument("inputs", type=int, nargs="+", help="one or more non-negative integers")
    args = parser.parse_args()
    try:
        source = args.program.read_text(encoding="utf-8")
        print(run(source, args.inputs))
    except (OSError, UnicodeError, LanguageError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
