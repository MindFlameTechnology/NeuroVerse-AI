"""Tests for goal planning and task status management."""

import unittest

from core.planning_engine import PlanningEngine, TaskPriority, TaskStatus


class PlanningEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = PlanningEngine()

    def test_creates_ordered_prioritized_pending_tasks(self) -> None:
        plan = self.engine.create_plan("build a small application")
        self.assertEqual(len(plan.tasks), 4)
        self.assertEqual([task.order for task in plan.tasks], [1, 2, 3, 4])
        self.assertEqual(plan.tasks[0].priority, TaskPriority.HIGH)
        self.assertTrue(all(task.status == TaskStatus.PENDING for task in plan.tasks))

    def test_uses_learning_goal_template(self) -> None:
        plan = self.engine.create_plan("learn Python")
        self.assertIn("learning", plan.tasks[0].title.lower())

    def test_can_complete_a_task(self) -> None:
        plan = self.engine.create_plan("organize my notes")
        task = plan.complete_task(1)
        self.assertEqual(task.status, TaskStatus.COMPLETE)
        self.assertEqual(plan.tasks[0].status, TaskStatus.COMPLETE)

    def test_rejects_empty_goals(self) -> None:
        with self.assertRaises(ValueError):
            self.engine.create_plan("  ")

    def test_rejects_unknown_task_order(self) -> None:
        plan = self.engine.create_plan("make dinner")
        with self.assertRaises(ValueError):
            plan.complete_task(99)


if __name__ == "__main__":
    unittest.main()