"""Configurable reasoning interface for NeuroVerse AI Core."""

import json
import logging
from dataclasses import dataclass
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from core.config import ModelSettings

logger = logging.getLogger("neuroverse.ai_engine")


class LanguageModel(Protocol):
    """Interface implemented by every language model provider."""

    def generate(self, prompt: str, context: list[str] | None = None) -> str:
        """Generate a response from a prompt and optional memory context."""


class LocalLanguageModel:
    """Small dependency-free provider used when no remote model is configured."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    def generate(self, prompt: str, context: list[str] | None = None) -> str:
        """Return a useful local response without requiring an API key."""
        memory_count = len(context or [])
        if memory_count:
            return (
                f"[{self.model_name}] I received your request: {prompt}\n"
                f"I can use {memory_count} stored memor"
                f"{'y' if memory_count == 1 else 'ies'} as context."
            )
        return f"[{self.model_name}] I received your request: {prompt}"


class HttpLanguageModel:
    """Provider for a simple JSON language-model HTTP endpoint.

    The endpoint is intentionally generic: it receives ``model``, ``prompt``,
    ``context``, and ``temperature`` and should return ``{"response": "..."}``.
    This keeps the core independent from any single vendor's SDK or API shape.
    """

    def __init__(self, settings: ModelSettings) -> None:
        if not settings.endpoint:
            raise ValueError("An endpoint is required for the HTTP provider.")
        self.settings = settings

    def generate(self, prompt: str, context: list[str] | None = None) -> str:
        """Send a request to the configured endpoint and return its response."""
        payload = {
            "model": self.settings.model,
            "prompt": prompt,
            "context": context or [],
            "temperature": self.settings.temperature,
        }
        request = Request(
            self.settings.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.settings.timeout_seconds) as response:
                result = json.load(response)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
            logger.exception("Language model request failed: %s", error)
            raise RuntimeError("The configured language model could not respond.") from error

        if not isinstance(result, dict) or not isinstance(result.get("response"), str):
            raise RuntimeError("The language model returned an invalid response.")
        return result["response"]


@dataclass
class AIEngine:
    """Coordinate prompts, memory context, and a language model provider."""

    model: LanguageModel

    def reason(self, prompt: str, memories: list[str] | None = None) -> str:
        """Ask the configured model to reason about a prompt."""
        cleaned_prompt = prompt.strip()
        if not cleaned_prompt:
            raise ValueError("A reasoning prompt cannot be empty.")
        logger.info("Reasoning request received.")
        return self.model.generate(cleaned_prompt, memories or [])


def create_ai_engine(settings: ModelSettings) -> AIEngine:
    """Build an AI engine from the configured provider name."""
    provider = settings.provider.strip().lower()
    if provider == "local":
        model: LanguageModel = LocalLanguageModel(settings.model)
    elif provider == "http":
        model = HttpLanguageModel(settings)
    else:
        raise ValueError(
            f"Unsupported model provider '{settings.provider}'. "
            "Use 'local' or 'http'."
        )

    logger.info("Configured language model provider: %s", provider)
    return AIEngine(model)