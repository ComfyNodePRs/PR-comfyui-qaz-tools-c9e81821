"""QazJinja — Jinja2 template rendering node."""

from __future__ import annotations


class QazJinja:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True}),
                "autorefresh": (["Yes", "No"], {"default": "No"}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, text: str, autorefresh: str):
        if autorefresh == "Yes":
            return float("NaN")

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_prompt"
    CATEGORY = "Qaz Tools"

    def get_prompt(self, text: str, autorefresh: str) -> tuple[str]:
        if text.strip() == "":
            return ("",)

        try:
            import jinja2

            env = jinja2.Environment()
            template = env.from_string(text)
            result = template.render()
        except ImportError:
            result = text
        except Exception:
            result = text

        return (result,)
