"""Interfaces reserved for future NeuroVerse engines.

The Learning Engine implementation lives in ``core/learning_engine.py`` and
follows the ``LearningEngine`` boundary below. Decision, Personality, and
Safety remain interfaces only in Version 0.4.
"""

from typing import Protocol


class LearningEngine(Protocol):
    """Future interface for learning from approved experiences or data."""

    name: str

    def learn(self, input_text: str) -> None:
        """Learn from an input using a future governed implementation."""


class DecisionEngine(Protocol):
    """Future interface for evaluating choices."""

    name: str

    def decide(self, options: list[str], context: str = "") -> str:
        """Select or explain a decision using a future implementation."""


class PersonalityEngine(Protocol):
    """Future interface for consistent interaction preferences and tone."""

    name: str

    def shape_response(self, response: str) -> str:
        """Apply future personality settings to a response."""


class SafetyEngine(Protocol):
    """Future interface for checking actions and outputs before execution."""

    name: str

    def check(self, content: str) -> bool:
        """Return whether content is safe to process or execute."""