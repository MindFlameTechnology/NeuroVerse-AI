"""Tests for central request coordination."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from core.ai_engine import AIEngine, LocalLanguageModel
from core.decision_engine import DecisionEngine
from core.learning_engine import JsonKnowledgeStore, LearningEngine
from core.memory_manager import MemoryManager
from core.orchestrator import Orchestrator
from core.planning_engine import PlanningEngine
from core.reasoning_engine import ReasoningEngine


class OrchestratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        root = Path(self.directory.name)
        self.memory_manager = MemoryManager(root / "memories.json")
        self.learning_engine = LearningEngine(
            JsonKnowledgeStore(root / "knowledge.json")
        )
        self.orchestrator = Orchestrator(
            reasoning_engine=ReasoningEngine(),
            planning_engine=PlanningEngine(),
            decision_engine=DecisionEngine(),
            learning_engine=self.learning_engine,
            memory_manager=self.memory_manager,
            ai_engine=AIEngine(LocalLanguageModel("test-model")),
        )

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_processes_memory_and_learning_together(self) -> None:
        result = self.orchestrator.process("remember I enjoy Python")

        self.assertTrue(result.succeeded)
        self.assertEqual(result.action, "remember")
        self.assertEqual(self.memory_manager.get_memories(), ["I enjoy Python"])
        self.assertEqual(len(self.learning_engine.get_knowledge().long_term_knowledge), 1)

    def test_processes_plan_decision_and_completion(self) -> None:
        plan_result = self.orchestrator.process("plan build a dashboard")
        decision_result = self.orchestrator.process("decide")
        complete_result = self.orchestrator.process("complete 1")

        self.assertTrue(plan_result.succeeded)
        self.assertEqual(plan_result.value[0].goal, "build a dashboard")
        self.assertEqual(decision_result.value.task_order, 1)
        self.assertEqual(complete_result.value[0].order, 1)

    def test_reason_command_analyzes_its_argument(self) -> None:
        result = self.orchestrator.process("reason build and test the Python API")

        self.assertTrue(result.succeeded)
        self.assertEqual(result.action, "reason")
        self.assertEqual(result.value.category.value, "engineering_goal")
        self.assertIs(result.reasoning, result.value)

    def test_invalid_and_empty_requests_are_safe(self) -> None:
        empty = self.orchestrator.process("   ")
        invalid = self.orchestrator.process("not a supported command")

        self.assertFalse(empty.succeeded)
        self.assertFalse(invalid.succeeded)
        self.assertEqual(invalid.action, "invalid")

    def test_exit_is_a_control_result(self) -> None:
        result = self.orchestrator.process("exit")

        self.assertTrue(result.succeeded)
        self.assertTrue(result.should_exit)


if __name__ == "__main__":
    unittest.main()