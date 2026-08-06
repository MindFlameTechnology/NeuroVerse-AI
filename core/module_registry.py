"""Extension points for future NeuroVerse modules."""

from dataclasses import dataclass, field
from typing import Protocol


class CoreModule(Protocol):
    """Minimal contract future voice, document, API, and robotics modules can use."""

    name: str

    def start(self) -> None:
        """Start the module when its dependencies are available."""

    def stop(self) -> None:
        """Stop the module and release its resources."""


@dataclass
class ModuleRegistry:
    """Register optional modules without coupling them to the core loop."""

    _modules: dict[str, CoreModule] = field(default_factory=dict)

    def register(self, module: CoreModule) -> None:
        """Register a module by its unique name."""
        self._modules[module.name] = module

    def names(self) -> list[str]:
        """Return registered module names."""
        return sorted(self._modules)