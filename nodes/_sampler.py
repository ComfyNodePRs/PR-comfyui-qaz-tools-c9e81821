"""Samplers — walk the command tree to generate prompt strings."""

from __future__ import annotations

import random
from typing import Iterator

from ._parser import Command, Literal, Sequence, Variant, Wildcard, parse
from ._wildcards import WildcardManager


class RandomSampler:
    def __init__(self, rand: random.Random, wildcard_manager: WildcardManager) -> None:
        self._rand = rand
        self._wm = wildcard_manager

    def sample(self, command: Command) -> str:
        """Generate one random prompt from the command tree."""
        if isinstance(command, Literal):
            return command.text
        if isinstance(command, Sequence):
            return "".join(self.sample(c) for c in command.tokens)
        if isinstance(command, Variant):
            chosen = self._rand.choice(command.options)
            return self.sample(chosen)
        if isinstance(command, Wildcard):
            values = self._wm.match(command.name)
            if len(values) == 0:
                return f"__{command.name}__"
            chosen = self._rand.choice(list(values))
            # Re-parse — wildcard values can themselves contain syntax
            return self.sample(parse(chosen))
        return ""


class CombinatorialSampler:
    def __init__(self, wildcard_manager: WildcardManager) -> None:
        self._wm = wildcard_manager

    def sample_all(self, command: Command) -> list[str]:
        """Generate all possible prompt combinations."""
        return list(self._gen(command))

    def _gen(self, command: Command) -> Iterator[str]:
        if isinstance(command, Literal):
            yield command.text
        elif isinstance(command, Sequence):
            yield from self._gen_sequence(command.tokens)
        elif isinstance(command, Variant):
            for option in command.options:
                yield from self._gen(option)
        elif isinstance(command, Wildcard):
            values = self._wm.match(command.name)
            if len(values) == 0:
                yield f"__{command.name}__"
            else:
                for v in values:
                    yield from self._gen(parse(v))

    def _gen_sequence(self, tokens: tuple[Command, ...]) -> Iterator[str]:
        if not tokens:
            yield ""
            return
        head_parts = list(self._gen(tokens[0]))
        tail_parts = list(self._gen_sequence(tokens[1:]))
        for h in head_parts:
            for t in tail_parts:
                yield h + t
