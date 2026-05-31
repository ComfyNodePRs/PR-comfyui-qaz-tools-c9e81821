"""QazOutput — display string in the UI."""

from __future__ import annotations


class QazOutput:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "default": ""}),
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "output_string"
    CATEGORY = "Qaz Tools"
    OUTPUT_NODE = True

    def output_string(self, text: str = ""):
        return {"ui": {"string": text}}
