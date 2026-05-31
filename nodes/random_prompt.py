"""QazRandomPrompt — random dynamic prompt with per-instance seed."""

from __future__ import annotations

import random as _random
from pathlib import Path

from ._parser import parse
from ._sampler import RandomSampler
from ._wildcards import WildcardManager


class QazRandomPrompt:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "dynamicPrompts": False}),
                "seed": ("INT", {"default": 0, "display": "number"}),
                "autorefresh": (["Yes", "No"], {"default": "No"}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, text: str, seed: int, autorefresh: str):
        return float("NaN")

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_prompt"
    CATEGORY = "Qaz Tools"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._rand = _random.Random()
        self._wm = None
        self._current_text = None
        self._command = None

    def get_prompt(self, text: str, seed: int, autorefresh: str) -> tuple[str]:
        if seed > 0:
            self._rand.seed(seed)

        if text.strip() == "":
            return ("",)

        if self._wm is None:
            self._wm = self._find_wildcards_root()

        if self._current_text != text:
            self._current_text = text
            self._command = parse(text)

        sampler = RandomSampler(self._rand, self._wm)
        result = sampler.sample(self._command)
        return (result,)

    def _find_wildcards_root(self) -> WildcardManager:
        from folder_paths import base_path

        root = Path(base_path) / "wildcards"
        root.mkdir(parents=True, exist_ok=True)
        return WildcardManager(root)
