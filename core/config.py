"""Application configuration for NeuroVerse AI Core."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ModelSettings:
    """Settings used to select and configure a language model provider."""

    provider: str = "local"
    model: str = "neuroverse-local-v1"
    endpoint: str = ""
    timeout_seconds: int = 30
    temperature: float = 0.2

    @classmethod
    def load(cls, path: Path | None = None) -> "ModelSettings":
        """Load settings from JSON, using safe defaults when unavailable."""
        settings_path = path or Path("config/model_settings.json")

        try:
            with settings_path.open("r", encoding="utf-8") as file:
                raw_settings: Any = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return cls()

        if not isinstance(raw_settings, dict):
            return cls()

        return cls(
            provider=_as_string(raw_settings.get("provider"), "local"),
            model=_as_string(raw_settings.get("model"), "neuroverse-local-v1"),
            endpoint=_as_string(raw_settings.get("endpoint"), ""),
            timeout_seconds=_as_positive_int(raw_settings.get("timeout_seconds"), 30),
            temperature=_as_temperature(raw_settings.get("temperature"), 0.2),
        )


def _as_string(value: Any, default: str) -> str:
    """Return a string setting or its default."""
    return value if isinstance(value, str) else default


def _as_positive_int(value: Any, default: int) -> int:
    """Return a positive integer setting or its default."""
    return value if isinstance(value, int) and value > 0 else default


def _as_temperature(value: Any, default: float) -> float:
    """Return a model temperature between zero and two or its default."""
    return value if isinstance(value, (int, float)) and 0 <= value <= 2 else default