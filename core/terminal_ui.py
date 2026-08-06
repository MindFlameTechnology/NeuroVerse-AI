"""Terminal presentation helpers for NeuroVerse AI Core."""

from datetime import datetime
from enum import Enum


class Color(str, Enum):
    """ANSI color codes used by terminal status messages."""

    RESET = "\033[0m"
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    DIM = "\033[2m"


class TerminalUI:
    """Render consistent timestamped messages for the terminal."""

    def __init__(self, color_enabled: bool | None = None) -> None:
        self.color_enabled = color_enabled if color_enabled is not None else True

    def status(self, message: str, color: Color = Color.CYAN) -> None:
        """Print a timestamped status message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = f"[{timestamp}]"
        if self.color_enabled:
            print(f"{color.value}{prefix} {message}{Color.RESET.value}")
        else:
            print(f"{prefix} {message}")

    def prompt(self) -> str:
        """Read one line of user input with a consistent prompt."""
        prompt = f"{Color.GREEN.value}> {Color.RESET.value}" if self.color_enabled else "> "
        return input(prompt).strip()