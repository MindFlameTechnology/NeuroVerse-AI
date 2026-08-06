"""Tests for registered engine lifecycle and lookup."""

import unittest

from core.module_registry import ModuleRegistry
from core.planning_engine import PlanningEngine
from core.reasoning_engine import ReasoningEngine


class ModuleRegistryTests(unittest.TestCase):
    def test_registers_and_retrieves_reasoning_and_planning(self) -> None:
        registry = ModuleRegistry()
        reasoning = ReasoningEngine()
        planning = PlanningEngine()
        registry.register(reasoning)
        registry.register(planning)

        self.assertEqual(registry.names(), ["planning", "reasoning"])
        self.assertIs(registry.get("reasoning"), reasoning)
        self.assertIs(registry.get("planning"), planning)

    def test_missing_module_has_clear_error(self) -> None:
        with self.assertRaisesRegex(KeyError, "missing"):
            ModuleRegistry().get("missing")


if __name__ == "__main__":
    unittest.main()