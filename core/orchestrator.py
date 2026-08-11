"""Central request coordination for NeuroVerse AI Core 0.5.1."""

from dataclasses import dataclass
import logging
from typing import Any

from core.ai_engine import AIEngine
from core.decision_engine import DecisionEngine
from core.learning_engine import LearningEngine
from core.memory_manager import MemoryManager
from core.planning_engine import Plan, PlanningEngine
from core.reasoning_engine import ReasoningEngine, ReasoningResult

logger = logging.getLogger("neuroverse.orchestrator")


@dataclass(frozen=True)
class OrchestrationResult:
    """A stable, presentation-independent result of one user request."""

    request: str
    action: str
    reasoning: ReasoningResult | None = None
    value: Any = None
    error: str | None = None
    should_exit: bool = False

    @property
    def succeeded(self) -> bool:
        """Return whether request processing completed without an error."""
        return self.error is None

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible result for future API clients."""
        return {
            "request": self.request,
            "action": self.action,
            "reasoning": self.reasoning.as_dict() if self.reasoning else None,
            "value": _serialize(self.value),
            "error": self.error,
            "should_exit": self.should_exit,
        }


class Orchestrator:
    """Coordinate existing engines without taking over their responsibilities.

    The Orchestrator owns request flow and shared state only. Classification,
    planning, decisions, learning, persistence, and model generation remain
    delegated to their existing engines.
    """

    name = "orchestrator"

    def __init__(
        self,
        reasoning_engine: ReasoningEngine,
        planning_engine: PlanningEngine,
        decision_engine: DecisionEngine,
        learning_engine: LearningEngine,
        memory_manager: MemoryManager,
        ai_engine: AIEngine,
    ) -> None:
        self.reasoning_engine = reasoning_engine
        self.planning_engine = planning_engine
        self.decision_engine = decision_engine
        self.learning_engine = learning_engine
        self.memory_manager = memory_manager
        self.ai_engine = ai_engine
        self.active_plan: Plan | None = None

    def start(self) -> None:
        """Start the coordinator; engine lifecycle stays with the registry."""
        logger.info("Orchestrator ready.")

    def stop(self) -> None:
        """Stop the coordinator without stopping its shared engines."""
        logger.info("Orchestrator stopped.")

    def process(self, request: str) -> OrchestrationResult:
        """Classify and process one request through the appropriate engines."""
        if not isinstance(request, str):
            return self._failure(request, "A request must be text.")

        cleaned_request = request.strip()
        if not cleaned_request:
            return self._failure(cleaned_request, "A request cannot be empty.")

        try:
            reasoning = self.reasoning_engine.analyze(cleaned_request)
            command, argument = self._command_parts(cleaned_request)
            logger.info("Processing request action=%s.", command)

            if command in {"exit", "quit"}:
                return OrchestrationResult(
                    cleaned_request,
                    command,
                    reasoning=reasoning,
                    should_exit=True,
                )
            if command == "what do you remember?":
                return self._success(cleaned_request, command, reasoning, self.memory_manager.get_memories())
            if command == "remember":
                return self._remember(cleaned_request, reasoning, argument)
            if command == "ask":
                return self._ask(cleaned_request, reasoning, argument)
            if command == "reason":
                if not argument:
                    return self._failure(
                        cleaned_request,
                        "Please provide a request after 'reason'.",
                        reasoning=reasoning,
                        action="reason",
                    )
                analyzed_request = self.reasoning_engine.analyze(argument)
                return self._success(
                    cleaned_request,
                    "reason",
                    analyzed_request,
                    analyzed_request,
                )
            if command == "plan":
                return self._create_plan(cleaned_request, reasoning, argument)
            if command == "complete":
                return self._complete_task(cleaned_request, reasoning, argument)
            if command == "knowledge":
                return self._success(
                    cleaned_request,
                    command,
                    reasoning,
                    self.learning_engine.get_knowledge(),
                )
            if command == "progress":
                return self._success(
                    cleaned_request,
                    command,
                    reasoning,
                    self.learning_engine.get_knowledge().projects,
                )
            if command == "recommend":
                return self._success(
                    cleaned_request,
                    command,
                    reasoning,
                    self.learning_engine.recommend_next_actions(),
                )
            if command == "learn":
                return self._success(
                    cleaned_request,
                    command,
                    reasoning,
                    self.learning_engine.learn_from_memories(
                        self.memory_manager.get_memories()
                    ),
                )
            if command == "decide":
                return self._decide(cleaned_request, reasoning)
            if command in {"help", "?"}:
                return self._success(cleaned_request, command, reasoning)

            return self._failure(
                cleaned_request,
                "Invalid command. Type 'help' to see available commands.",
                reasoning=reasoning,
                action="invalid",
            )
        except (OSError, RuntimeError, TypeError, ValueError) as error:
            logger.warning(
                "Request processing failed action=%s error=%s",
                cleaned_request.split(maxsplit=1)[0].lower(),
                error,
            )
            return self._failure(
                cleaned_request,
                str(error),
                reasoning=locals().get("reasoning"),
                action="error",
            )

    def _remember(
        self,
        request: str,
        reasoning: ReasoningResult,
        memory_text: str,
    ) -> OrchestrationResult:
        if not memory_text:
            return self._failure(
                request,
                "Please provide text to remember.",
                reasoning=reasoning,
                action="remember",
            )
        self.memory_manager.remember(memory_text)
        knowledge = self.learning_engine.learn_from_memories(
            self.memory_manager.get_memories()
        )
        return self._success(request, "remember", reasoning, knowledge)

    def _ask(
        self,
        request: str,
        reasoning: ReasoningResult,
        prompt: str,
    ) -> OrchestrationResult:
        if not prompt:
            return self._failure(
                request,
                "Please provide a question after 'ask'.",
                reasoning=reasoning,
                action="ask",
            )
        response = self.ai_engine.reason(prompt, self.memory_manager.get_memories())
        return self._success(request, "ask", reasoning, response)

    def _create_plan(
        self,
        request: str,
        reasoning: ReasoningResult,
        goal: str,
    ) -> OrchestrationResult:
        if not goal:
            return self._failure(
                request,
                "Please provide a goal after 'plan'.",
                reasoning=reasoning,
                action="plan",
            )
        self.active_plan = self.planning_engine.create_plan(goal)
        project = self.learning_engine.track_plan(self.active_plan)
        return self._success(request, "plan", reasoning, (self.active_plan, project))

    def _complete_task(
        self,
        request: str,
        reasoning: ReasoningResult,
        task_number: str,
    ) -> OrchestrationResult:
        if self.active_plan is None:
            return self._failure(
                request,
                "Create a plan first with 'plan <goal>'.",
                reasoning=reasoning,
                action="complete",
            )
        try:
            order = int(task_number)
        except (TypeError, ValueError):
            return self._failure(
                request,
                "Use 'complete <number>' with a task from the active plan.",
                reasoning=reasoning,
                action="complete",
            )
        task = self.active_plan.complete_task(order)
        project = self.learning_engine.track_plan(self.active_plan)
        return self._success(request, "complete", reasoning, (task, project))

    def _decide(
        self,
        request: str,
        reasoning: ReasoningResult,
    ) -> OrchestrationResult:
        if self.active_plan is None:
            return self._failure(
                request,
                "Create a plan first with 'plan <goal>'.",
                reasoning=reasoning,
                action="decide",
            )
        return self._success(
            request,
            "decide",
            reasoning,
            self.decision_engine.decide(self.active_plan),
        )

    @staticmethod
    def _command_parts(request: str) -> tuple[str, str]:
        lowered = request.lower()
        if lowered == "what do you remember?":
            return lowered, ""
        command, _, argument = lowered.partition(" ")
        return command, request[len(command) :].strip() if argument else ""

    @staticmethod
    def _success(
        request: str,
        action: str,
        reasoning: ReasoningResult,
        value: Any = None,
    ) -> OrchestrationResult:
        return OrchestrationResult(request, action, reasoning, value)

    @staticmethod
    def _failure(
        request: Any,
        error: str,
        reasoning: ReasoningResult | None = None,
        action: str = "error",
    ) -> OrchestrationResult:
        request_text = request if isinstance(request, str) else str(request)
        return OrchestrationResult(
            request_text,
            action,
            reasoning=reasoning,
            error=error,
        )


def _serialize(value: Any) -> object:
    """Serialize common engine values without coupling engines together."""
    if hasattr(value, "as_dict"):
        return value.as_dict()
    if isinstance(value, (list, tuple)):
        return [_serialize(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _serialize(item) for key, item in value.items()}
    return value