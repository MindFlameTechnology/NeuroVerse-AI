"""Memory storage and retrieval for NeuroVerse AI Core V1."""

import json
from pathlib import Path


class MemoryManager:
    """Manage memories stored in a local JSON file."""

    def __init__(self, storage_path: Path | None = None) -> None:
        """Set the storage location and ensure it is ready to use."""
        self.storage_path = storage_path or Path("memory/memories.json")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.storage_path.exists():
            self._write_memories([])

    def remember(self, text: str) -> None:
        """Add a memory and save the updated collection."""
        memories = self.get_memories()
        memories.append(text)
        self._write_memories(memories)

    def get_memories(self) -> list[str]:
        """Return every stored memory in the order it was added."""
        try:
            with self.storage_path.open("r", encoding="utf-8") as file:
                memories = json.load(file)
        except (json.JSONDecodeError, OSError):
            # A broken or unreadable file should not crash the terminal loop.
            return []

        if not isinstance(memories, list):
            return []

        return [memory for memory in memories if isinstance(memory, str)]

    def _write_memories(self, memories: list[str]) -> None:
        """Write memories to disk in a readable JSON format."""
        with self.storage_path.open("w", encoding="utf-8") as file:
            json.dump(memories, file, indent=2)
            file.write("\n")