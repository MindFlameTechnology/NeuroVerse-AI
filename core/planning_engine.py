"""Goal decomposition and task planning for NeuroVerse."""

from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger("neuroverse.planning_engine")


class TaskPriority(str, Enum):
    """Priority levels assigned to planned tasks."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TaskStatus(str, Enum):
    """Completion states for planned tasks."""

    PENDING = "pending"
    COMPLETE = "complete"


@dataclass
class PlanTask:
    """One ordered task within a plan."""

    order: int
    title: str
    priority: TaskPriority
    status: TaskStatus = TaskStatus.PENDING

    def as_dict(self) -> dict[str, object]:
        """Return a serializable task representation."""
        return {
            "order": self.order,
            "title": self.title,
            "priority": self.priority.value,
            "status": self.status.value,
        }


@dataclass
class Plan:
    """An ordered set of tasks generated from a goal."""

    goal: str
    tasks: list[PlanTask] = field(default_factory=list)

    def complete_task(self, order: int) -> PlanTask:
        """Mark one task complete and return it."""
        for task in self.tasks:
            if task.order == order:
                task.status = TaskStatus.COMPLETE
                return task
        raise ValueError(f"No task exists with order {order}.")

    def as_dict(self) -> dict[str, object]:
        """Return a serializable plan representation."""
        return {
            "goal": self.goal,
            "tasks": [task.as_dict() for task in self.tasks],
        }


class PlanningEngine:
    """Convert plain-language goals into practical ordered task lists."""

    name = "planning"

    def start(self) -> None:
        """Start the engine; reserved for future lifecycle management."""
        logger.info("Planning Engine ready.")

    def stop(self) -> None:
        """Stop the engine; reserved for future lifecycle management."""
        logger.info("Planning Engine stopped.")

    def create_plan(self, goal: str) -> Plan:
        """Create an ordered plan with priorities and pending statuses."""
        cleaned_goal = goal.strip()
        if not cleaned_goal:
            raise ValueError("A planning goal cannot be empty.")

        task_titles = self._task_titles_for(cleaned_goal.lower())
        priorities = (
            TaskPriority.HIGH,
            TaskPriority.HIGH,
            TaskPriority.MEDIUM,
            TaskPriority.LOW,
        )
        plan = Plan(
            goal=cleaned_goal,
            tasks=[
                PlanTask(order=index, title=title, priority=priorities[index - 1])
                for index, title in enumerate(task_titles, start=1)
            ],
        )
        logger.info("Created plan with %d tasks.", len(plan.tasks))
        return plan

    @staticmethod
    def _task_titles_for(goal: str) -> tuple[str, ...]:
        """Choose a useful four-step decomposition for the goal domain."""
        if any(word in goal for word in ("learn", "study", "understand")):
            return (
                "Define the learning outcome and current knowledge level.",
                "Gather reliable resources for the topic.",
                "Study the material and practice with a small exercise.",
                "Review progress and choose the next learning milestone.",
            )

        if any(word in goal for word in ("build", "create", "develop", "make")):
            return (
                "Clarify the desired result and acceptance criteria.",
                "Choose an approach and break the work into milestones.",
                "Complete the implementation in small, testable steps.",
                "Review the result and identify follow-up improvements.",
            )

        return (
            "Clarify the desired result and define what success means.",
            "Identify the resources, constraints, and dependencies.",
            "Complete the highest-priority actions in order.",
            "Review the outcome and mark remaining follow-up work.",
        )