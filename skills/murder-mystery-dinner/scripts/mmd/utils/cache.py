"""Shim for the original model cache: the skill has no model to cache."""

from typing import Any


class LLMCache:
    """The agents ask for a model per tier; here there is none (Claude is the model)."""

    @classmethod
    def get_model(cls, tier: str) -> Any:
        return None
