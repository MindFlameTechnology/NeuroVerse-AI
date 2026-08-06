"""Tests for learning, knowledge persistence, and project recommendations."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from core.learning_engine import (
    JsonKnowledgeStore,
    LearningEngine,
    MemoryType,
)
from core.planning_engine import PlanningEngine


class LearningEngineTests(unittest.TestCase):
    def test_classifies_temporary_and_long_term_memories(self) -> None:
        with TemporaryDirectory() as directory:
            engine = LearningEngine(
                JsonKnowledgeStore(Path(directory) / "knowledge.json")
            )
            knowledge = engine.learn_from_memories(
                [
                    "I enjoy Python",
                    "today I need to finish the report",
                    "I enjoy Python",
                ]
            )

            self.assertEqual(len(knowledge.temporary_memories), 1)
            self.assertEqual(len(knowledge.long_term_knowledge), 1)
            self.assertEqual(
                knowledge.long_term_knowledge[0].memory_type,
                MemoryType.LONG_TERM,
            )
            self.assertEqual(knowledge.long_term_knowledge[0].occurrences, 2)

    def test_summarizes_recurring_interests(self) -> None:
        with TemporaryDirectory() as directory:
            engine = LearningEngine(
                JsonKnowledgeStore(Path(directory) / "knowledge.json")
            )
            knowledge = engine.learn_from_memories(
                ["I enjoy Python", "I am learning Python", "I like music"]
            )

            self.assertEqual(knowledge.interest_summaries[0].topic, "python")
            self.assertEqual(knowledge.interest_summaries[0].mentions, 2)

    def test_stores_learned_knowledge_separately(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "learned.json"
            engine = LearningEngine(JsonKnowledgeStore(path))
            engine.learn_from_memories(["I prefer calm workspaces"])

            raw_data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("long_term_knowledge", raw_data)
            self.assertNotIn("memories", raw_data)
            reloaded = LearningEngine(JsonKnowledgeStore(path))
            self.assertEqual(len(reloaded.get_knowledge().long_term_knowledge), 1)

    def test_tracks_progress_and_recommends_next_action(self) -> None:
        with TemporaryDirectory() as directory:
            engine = LearningEngine(
                JsonKnowledgeStore(Path(directory) / "knowledge.json")
            )
            plan = PlanningEngine().create_plan("build a dashboard")
            project = engine.track_plan(plan)
            self.assertEqual(project.status, "in_progress")
            self.assertIn("Continue 'build a dashboard'", engine.recommend_next_actions()[0])

            plan.complete_task(1)
            project = engine.track_plan(plan)
            self.assertEqual(project.completed_tasks, 1)
            self.assertEqual(project.total_tasks, 4)

    def test_records_completed_goals(self) -> None:
        with TemporaryDirectory() as directory:
            engine = LearningEngine(
                JsonKnowledgeStore(Path(directory) / "knowledge.json")
            )
            plan = PlanningEngine().create_plan("make dinner")
            for task in plan.tasks:
                plan.complete_task(task.order)
            project = engine.track_plan(plan)

            self.assertEqual(project.status, "complete")
            self.assertEqual(engine.get_knowledge().completed_goals, ["make dinner"])
            self.assertTrue(
                any("Review the completed goal" in item for item in engine.recommend_next_actions())
            )


if __name__ == "__main__":
    unittest.main()