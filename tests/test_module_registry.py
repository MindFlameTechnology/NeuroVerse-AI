"""Tests for registered engine lifecycle and lookup."""

import unittest

from core.module_registry import ModuleRegistry
from core.decision_engine import DecisionEngine
from core.learning_engine import JsonKnowledgeStore, LearningEngine
from core.planning_engine import PlanningEngine
from core.reasoning_engine import ReasoningEngine
from pathlib import Path
from tempfile import TemporaryDirectory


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

    def test_learning_engine_can_be_registered(self) -> None:
        with TemporaryDirectory() as directory:
            registry = ModuleRegistry()
            learning = LearningEngine(
                JsonKnowledgeStore(Path(directory) / "knowledge.json")
            )
            registry.register(learning)
            self.assertEqual(registry.names(), ["learning"])
            self.assertIs(registry.get("learning"), learning)

    def test_decision_engine_can_be_registered(self) -> None:
        registry = ModuleRegistry()
        decision = DecisionEngine()
        registry.register(decision)
        self.assertEqual(registry.names(), ["decision"])
        self.assertIs(registry.get("decision"), decision)


if __name__ == "__main__":
    unittest.main()