"""QazTextSwitch — 2-way text switch with literal input support."""

from __future__ import annotations


class QazTextSwitch:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "select": ("INT", {"default": 1, "min": 1, "max": 2}),
            },
            "optional": {
                "text1": ("STRING", {"multiline": True, "default": ""}),
                "text2": ("STRING", {"multiline": True, "default": ""}),
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "execute"
    CATEGORY = "Qaz Tools"

    def execute(self, select: int, text1: str = "", text2: str = ""):
        return (text1 if select == 1 else text2,)


class QazTextIndexSwitch:
    @classmethod
    def INPUT_TYPES(cls):
        inputs: dict = {
            "required": {
                "index": ("INT", {"default": 0, "min": 0, "max": 4}),
            },
            "optional": {},
        }
        for i in range(5):
            inputs["optional"][f"text{i}"] = ("STRING", {"multiline": True, "default": ""})
        return inputs

    RETURN_TYPES = ("STRING",)
    FUNCTION = "execute"
    CATEGORY = "Qaz Tools"

    def execute(self, index: int = 0, **kwargs):
        key = f"text{index}"
        return (kwargs.get(key, ""),)
