"""Wildcard manager — loads .txt files from ComfyUI's wildcards directory."""

from __future__ import annotations

import logging
from fnmatch import fnmatch
from pathlib import Path

logger = logging.getLogger(__name__)


class WildcardManager:
    def __init__(self, root: Path | None = None) -> None:
        self._root = root
        self._values: dict[str, WildcardValues] = {}

    @property
    def root(self) -> Path | None:
        return self._root

    def match(self, name: str) -> WildcardValues:
        if name in self._values:
            return self._values[name]

        if self._root is None or not self._root.exists():
            return WildcardValues.EMPTY

        # Try direct match first
        for path in self._root.rglob("*.txt"):
            if path.name.startswith("."):
                continue
            relative = path.relative_to(self._root)
            key = str(relative.with_suffix("")).replace("\\", "/")
            if fnmatch(key, name):
                values = self._load_file(path)
                self._values[name] = values
                return values

            # Also match without extension
            if fnmatch(relative.stem, name):
                values = self._load_file(path)
                self._values[name] = values
                return values

        return WildcardValues.EMPTY

    def _load_file(self, path: Path) -> WildcardValues:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            logger.warning("Failed to read wildcard file %s: %s", path, exc)
            return WildcardValues.EMPTY

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        return WildcardValues(tuple(lines))


class WildcardValues:
    __slots__ = ("_values",)

    EMPTY: WildcardValues

    def __init__(self, values: tuple[str, ...]) -> None:
        self._values = values

    def __len__(self) -> int:
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __getitem__(self, idx: int) -> str:
        return self._values[idx]

    def items(self):
        return self._values


WildcardValues.EMPTY = WildcardValues(())
