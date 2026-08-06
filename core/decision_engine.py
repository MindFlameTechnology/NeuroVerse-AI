"""Priority-based action selection for NeuroVerse."""

from dataclasses import dataclass
import logging

from core.planning_engine import Plan, PlanTask, TaskPriority, TaskStatus

logger = logging.getLogger("neuroverse.decision_engine")


@dataclass(frozen=True)
class Decision:
    """A transparent decision made from the current plan."""

    action: str | None
    reason: str
    confidence_score: float
    task_order: int | None = None

    @property
    def confidence(self) -> float:
        """Alias for clients that use the shorter confidence field name."""
        return self.confidence_score

    def as_dict(self) -> dict[str, object]:
        """Return a serializable decision representation."""
        return {
            "action": self.action,
            "reason": self.reason,
            "confidence_score": self.confidence_score,
            "task_order": self.task_order,
        }


class DecisionEngine:
    """Select the highest-priority pending task from a plan."""

    name = "decision"

    _PRIORITY_RANK = {
        TaskPriority.HIGH: 3,
        TaskPriority.MEDIUM: 2,
        TaskPriority.LOW: 1,
    }
    _PRIORITY_CONFIDENCE = {
        TaskPriority.HIGH: 0.95,
        TaskPriority.MEDIUM: 0.9,
        TaskPriority.LOW: 0.85,
    }

    def start(self) -> None:
        """Start the engine; reserved for future decision policies."""
        logger.info("Decision Engine ready.")

    def stop(self) -> None:
        """Stop the engine; reserved for future decision policies."""
        logger.info("Decision Engine stopped.")

    def decide(self, plan: Plan) -> Decision:
        """Choose the highest-priority pending task from ``plan``.

        When priorities tie, the task with the lowest order is selected. A
        completed task is never selected, and an empty or fully completed plan
        returns a safe no-action decision.
        """
        pending_tasks = [
            task for task in plan.tasks if task.status is TaskStatus.PENDING
        ]
        if not pending_tasks:
            decision = Decision(
                action=None,
                reason="There are no pending tasks to act on.",
                confidence_score=0.0,
            )
            logger.info("No pending task available for decision.")
            return decision

        selected_task = min(
            pending_tasks,
            key=lambda task: (-self._PRIORITY_RANK[task.priority], task.order),
        )
        decision = self._decision_for(selected_task)
        logger.info(
            "Selected task %d with %s priority.",
            selected_task.order,
            selected_task.priority.value,
        )
        return decision

    def select_next_task(self, plan: Plan) -> PlanTask | None:
        """Return the selected task, or ``None`` when no task is pending."""
        pending_tasks = [
            task for task in plan.tasks if task.status is TaskStatus.PENDING
        ]
        if not pending_tasks:
            return None
        return min(
            pending_tasks,
            key=lambda task: (-self._PRIORITY_RANK[task.priority], task.order),
        )

    def _decision_for(self, task: PlanTask) -> Decision:
        """Build the explainable result for one selected task."""
        return Decision(
            action=task.title,
            reason=(
                f"Selected task {task.order} because it is the highest-priority "
                f"pending task ({task.priority.value})."
            ),
            confidence_score=self._PRIORITY_CONFIDENCE[task.priority],
            task_order=task.order,
        )