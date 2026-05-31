r"""Recursive descent parser for dynamic prompt syntax.

Grammar:
    prompt  ::= chunk*
    chunk   ::= variant | wildcard | literal
    variant ::= "{" ( variant_option "|" )* variant_option "}"
    wildcard::= "__" name "__"
    literal ::= ( escaped_char | non_special_char )*

Special chars: { } | \
Escape with backslash: \{ \} \| \\
"""

from __future__ import annotations

from dataclasses import dataclass, field


class ParseError(ValueError):
    pass


# ── AST nodes ────────────────────────────────────────────────────

@dataclass(frozen=True)
class Command:
    pass


@dataclass(frozen=True)
class Literal(Command):
    text: str


@dataclass(frozen=True)
class Variant(Command):
    options: tuple[Command, ...]

    @property
    def min_bound(self) -> int:
        return 1

    @property
    def max_bound(self) -> int:
        return 1

    @property
    def separator(self) -> str:
        return ","


@dataclass(frozen=True)
class Wildcard(Command):
    name: str


@dataclass(frozen=True)
class Sequence(Command):
    tokens: tuple[Command, ...]


# ── Parser ───────────────────────────────────────────────────────

class Parser:
    def __init__(self, text: str) -> None:
        self._text = text
        self._pos = 0

    def parse(self) -> Command:
        tokens = self._parse_until(end={"}", "|"})
        if self._pos < len(self._text):
            raise ParseError(
                f"Unexpected character {self._text[self._pos]!r} at pos {self._pos}"
            )
        return self._simplify(tokens)

    # ── internal ───────────────────────────────────────────────

    def _peek(self, n: int = 1) -> str:
        return self._text[self._pos : self._pos + n]

    def _advance(self, n: int = 1) -> None:
        self._pos += n

    def _parse_until(self, end: set[str]) -> list[Command]:
        tokens: list[Command] = []
        lit_buf: list[str] = []

        def flush_lit() -> None:
            if lit_buf:
                tokens.append(Literal("".join(lit_buf)))
                lit_buf.clear()

        while self._pos < len(self._text):
            c = self._text[self._pos]

            if c in end:
                break

            if c == "\\":
                self._advance()  # skip backslash
                if self._pos < len(self._text):
                    lit_buf.append(self._text[self._pos])
                    self._advance()
                continue

            if c == "{":
                flush_lit()
                tokens.append(self._parse_variant())
                continue

            if c == "_" and self._peek(2) == "__":
                flush_lit()
                tokens.append(self._parse_wildcard())
                continue

            lit_buf.append(c)
            self._advance()

        flush_lit()
        return tokens

    def _parse_variant(self) -> Command:
        self._advance()  # skip "{"

        options: list[Command] = []
        while True:
            children = self._parse_until(end={"|", "}"})
            options.append(self._simplify(children))

            if self._pos >= len(self._text):
                raise ParseError("Unclosed variant — missing }")

            c = self._text[self._pos]
            self._advance()  # skip | or }

            if c == "}":
                break
            # c == "|": continue to next option

        if not options:
            return Literal("")

        if len(options) == 1:
            return options[0]

        return Variant(tuple(options))

    def _parse_wildcard(self) -> Command:
        self._advance(2)  # skip "__"

        name_parts: list[str] = []
        while self._pos < len(self._text):
            if self._text[self._pos] == "_" and self._peek(2) == "__":
                self._advance(2)
                break
            name_parts.append(self._text[self._pos])
            self._advance()
        else:
            raise ParseError("Unclosed wildcard — missing __")

        name = "".join(name_parts)
        return Wildcard(name)

    @staticmethod
    def _simplify(tokens: list[Command]) -> Command:
        if not tokens:
            return Literal("")
        if len(tokens) == 1:
            return tokens[0]
        # Merge adjacent literals
        merged: list[Command] = []
        for t in tokens:
            if (
                merged
                and isinstance(merged[-1], Literal)
                and isinstance(t, Literal)
            ):
                merged[-1] = Literal(merged[-1].text + t.text)
            else:
                merged.append(t)
        if len(merged) == 1:
            return merged[0]
        return Sequence(tuple(merged))


def parse(text: str) -> Command:
    return Parser(text).parse()
