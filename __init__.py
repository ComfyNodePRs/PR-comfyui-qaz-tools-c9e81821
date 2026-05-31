"""
comfyui-qaz-tools — personal ComfyUI custom node toolkit.

Nodes:
    QazRandomPrompt         — wildcard + {a|b} random prompt generation
    QazCombinatorialPrompt  — all-combinations prompt generation
    QazJinja                — Jinja2 template rendering
    QazOutput               — display string in UI
"""

from .nodes.random_prompt import QazRandomPrompt
from .nodes.combinatorial_prompt import QazCombinatorialPrompt
from .nodes.jinja_prompt import QazJinja
from .nodes.output_node import QazOutput
from .nodes.text_switch import QazTextSwitch, QazTextIndexSwitch

NODE_CLASS_MAPPINGS = {
    "QazRandomPrompt": QazRandomPrompt,
    "QazCombinatorialPrompt": QazCombinatorialPrompt,
    "QazJinja": QazJinja,
    "QazOutput": QazOutput,
    "QazTextSwitch": QazTextSwitch,
    "QazTextIndexSwitch": QazTextIndexSwitch,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "QazRandomPrompt": "Random Prompt",
    "QazCombinatorialPrompt": "Combinatorial Prompt",
    "QazJinja": "Jinja2 Template",
    "QazOutput": "Output String",
    "QazTextSwitch": "Text Switch (2-way)",
    "QazTextIndexSwitch": "Text Switch (Index)",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
