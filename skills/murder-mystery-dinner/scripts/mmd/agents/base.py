"""Capture shim replacing the original LangChain-based BaseAgent.

In the original project every agent builds a system prompt and a user message and then
asks an LLM for output that fits a Pydantic schema. In this skill Claude is that LLM, so
``invoke`` does not call a model: it raises ``BriefCaptured`` carrying exactly what the
original would have sent (system prompt, user message, output schema). The CLI turns that
into a "brief" for Claude to answer, and validates the answer against the same schema.

Derived from mystery-agents (MIT, Juanje Ojeda).
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from mmd.models.state import GameState
from mmd.utils.constants import LANG_CODE_ENGLISH
from mmd.utils.i18n import get_language_name
from mmd.utils.prompts import FICTION_CONTEXT


class StructuredOutputError(ValueError):
    """The answer did not match the expected structured output schema."""


class BriefCaptured(Exception):
    """Raised by ``invoke`` to hand the request back to the caller instead of calling a model."""

    def __init__(
        self, system_prompt: str, user_message: str, schema: type[BaseModel] | None
    ) -> None:
        super().__init__("brief captured")
        self.system_prompt = system_prompt
        self.user_message = user_message
        self.schema = schema


class BaseAgent:
    """Same surface as the original, minus the model."""

    def __init__(self, llm: Any = None, response_format: type[BaseModel] | None = None) -> None:
        self.llm = llm
        self.response_format = response_format

    def get_system_prompt(self, state: GameState) -> str:  # pragma: no cover - overridden
        return ""

    def get_response_format(self, state: GameState) -> type[BaseModel] | None:
        return self.response_format

    def _mock_output(self, state: GameState) -> GameState:
        return state

    def _should_use_mock(self, state: GameState) -> bool:
        """Dry-run mocks are not part of the skill."""
        return False

    def _get_language_injection(self, state: GameState) -> str:
        if state.config.language == LANG_CODE_ENGLISH:
            return ""
        target_lang = get_language_name(state.config.language)
        return f"""

---
CRITICAL LANGUAGE REQUIREMENTS (HIGHEST PRIORITY):

1. Output Language: ALL creative and narrative content (descriptions, dialogues,
   names, backstories, secrets, motives, etc.) MUST be written in fluent,
   natural {target_lang}.

2. JSON Structure Integrity: Keep ALL JSON keys in English.
   NEVER translate field names.

3. Context Consistency: Input context may already be in {target_lang}.
   Maintain narrative consistency and continue in that language.

4. Cultural Adaptation: Use culturally appropriate expressions, idioms,
   and references for {target_lang} speakers.

These requirements override any language assumptions in the instructions above.
"""

    def full_system_prompt(self, state: GameState) -> str:
        return FICTION_CONTEXT + self.get_system_prompt(state) + self._get_language_injection(state)

    def invoke(self, state: GameState, user_message: str = "") -> Any:
        raise BriefCaptured(
            self.full_system_prompt(state),
            user_message
            or "Generate the required output based on the system prompt and current state.",
            self.get_response_format(state),
        )
