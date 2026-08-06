"""Tests for priority-based action selection."""

import unittest

from core.decision_engine import DecisionEngine
from core.planning_engine import Plan, PlanTask, TaskPriority, TaskStatus


class DecisionEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = DecisionEngine()

    def test_selects_highest_priority_pending_task(self) -> None:
        plan = Plan(
            goal="test decisions",
            tasks=[
                PlanTask(1, "Low action", TaskPriority.LOW),
                PlanTask(2, "High action", TaskPriority.HIGH),
                PlanTask(3, "Medium action", TaskPriority.MEDIUM),
            ],
        )

        decision = self.engine.decide(plan)

        self.assertEqual(decision.action, "High action")
        self.assertEqual(decision.task_order, 2)
        self.assertEqual(decision.confidence_score, 0.95)
        self.assertIn("highest-priority", decision.reason)

    def test_ignores_completed_high_priority_tasks(self) -> None:
        plan = Plan(
            goal="continue work",
            tasks=[
                PlanTask(
                    1,
                    "Already done",
                    TaskPriority.HIGH,
                    TaskStatus.COMPLETE,
                ),
                PlanTask(2, "Next action", TaskPriority.MEDIUM),
            ],
        )

        decision = self.engine.decide(plan)

        self.assertEqual(decision.action, "Next action")
        self.assertEqual(decision.task_order, 2)

    def test_uses_order_as_tie_breaker(self) -> None:
        plan = Plan(
            goal="tie break",
            tasks=[
                PlanTask(4, "Later high action", TaskPriority.HIGH),
                PlanTask(2, "Earlier high action", TaskPriority.HIGH),
            ],
        )

        decision = self.engine.decide(plan)

        self.assertEqual(decision.action, "Earlier high action")
        self.assertEqual(decision.task_order, 2)

    def test_returns_safe_no_action_for_empty_plan(self) -> None:
        decision = self.engine.decide(Plan(goal="nothing to do"))

        self.assertIsNone(decision.action)
        self.assertEqual(decision.confidence_score, 0.0)
        self.assertIn("no pending tasks", decision.reason.lower())

    def test_serializes_decision(self) -> None:
        plan = Plan(
            goal="serialize",
            tasks=[PlanTask(1, "Do it", TaskPriority.LOW)],
        )

        result = self.engine.decide(plan).as_dict()

        self.assertEqual(result["action"], "Do it")
        self.assertEqual(result["confidence_score"], 0.85)


if __name__ == "__main__":
    unittest.main()