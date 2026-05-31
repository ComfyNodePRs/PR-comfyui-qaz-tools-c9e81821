"""QazCombinatorialPrompt — all combinations of dynamic prompt."""

from __future__ import annotations

import random as _random
import itertools
from pathlib import Path

from ._parser import parse
from ._sampler import CombinatorialSampler
from ._wildcards import WildcardManager


class QazCombinatorialPrompt:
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
        self._iterator = None

    def get_prompt(self, text: str, seed: int, autorefresh: str) -> tuple[str]:
        if text.strip() == "":
            return ("",)

        if self._wm is None:
            self._wm = self._find_wildcards_root()

        if self._current_text != text:
            self._current_text = text
            self._command = parse(text)
            sampler = CombinatorialSampler(self._wm)
            all_prompts = sampler.sample_all(self._command)
            if seed > 0:
                rng = _random.Random(seed)
                rng.shuffle(all_prompts)
            self._iterator = itertools.cycle(all_prompts)

        if self._iterator is None:
            return ("",)

        try:
            result = next(self._iterator)
        except StopIteration:
            return ("",)

        return (result,)

    def _find_wildcards_root(self) -> WildcardManager:
        from folder_paths import base_path

        root = Path(base_path) / "wildcards"
        root.mkdir(parents=True, exist_ok=True)
        return WildcardManager(root)
