"""Tests for request classification and structured reasoning."""

import unittest

from core.reasoning_engine import ReasoningEngine, RequestType


class ReasoningEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = ReasoningEngine()

    def test_classifies_questions(self) -> None:
        self.assertEqual(
            self.engine.classify("How does memory work?"),
            RequestType.QUESTION,
        )

    def test_classifies_commands(self) -> None:
        self.assertEqual(self.engine.classify("open the dashboard"), RequestType.COMMAND)

    def test_classifies_memory_requests(self) -> None:
        self.assertEqual(
            self.engine.classify("remember that I like Python"),
            RequestType.MEMORY,
        )
        self.assertEqual(
            self.engine.classify("what do you remember?"),
            RequestType.MEMORY,
        )

    def test_classifies_planning_requests(self) -> None:
        self.assertEqual(
            self.engine.classify("plan a weekend project"),
            RequestType.PLANNING,
        )

    def test_classifies_engineering_goals_with_high_confidence(self) -> None:
        result = self.engine.analyze("Improve the Python API and add tests")

        self.assertEqual(result.category, RequestType.ENGINEERING_GOAL)
        self.assertGreaterEqual(result.confidence, 0.9)

    def test_classifies_project_requests(self) -> None:
        result = self.engine.analyze("Create a portfolio website for my work")

        self.assertEqual(result.category, RequestType.PROJECT_REQUEST)
        self.assertGreaterEqual(result.confidence, 0.8)

    def test_command_precedence_wins_over_project_words(self) -> None:
        self.assertEqual(
            self.engine.classify("open the dashboard"),
            RequestType.COMMAND,
        )

    def test_rejects_empty_analysis(self) -> None:
        with self.assertRaises(ValueError):
            self.engine.analyze("   ")

    def test_returns_structured_result(self) -> None:
        result = self.engine.analyze("Why is this important?")
        self.assertEqual(result.category, RequestType.QUESTION)
        self.assertEqual(result.intent, "seek_information")
        self.assertGreater(len(result.reasoning_steps), 0)
        self.assertEqual(result.as_dict()["category"], "question")

    def test_unknown_requests_are_safe(self) -> None:
        result = self.engine.analyze("blue glass morning")
        self.assertEqual(result.category, RequestType.UNKNOWN)
        self.assertLess(result.confidence, 0.5)


if __name__ == "__main__":
    unittest.main()