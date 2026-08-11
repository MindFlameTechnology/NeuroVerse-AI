"""Request classification and structured reasoning for NeuroVerse."""

from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger("neuroverse.reasoning_engine")


class RequestType(str, Enum):
    """Supported high-level request categories."""

    QUESTION = "question"
    COMMAND = "command"
    MEMORY = "memory"
    PLANNING = "planning"
    ENGINEERING_GOAL = "engineering_goal"
    PROJECT_REQUEST = "project_request"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ReasoningResult:
    """Structured result produced by the Reasoning Engine."""

    request: str
    category: RequestType
    intent: str
    reasoning_steps: tuple[str, ...]
    confidence: float

    def as_dict(self) -> dict[str, object]:
        """Return a serializable representation for future API clients."""
        return {
            "request": self.request,
            "category": self.category.value,
            "intent": self.intent,
            "reasoning_steps": list(self.reasoning_steps),
            "confidence": self.confidence,
        }


class ReasoningEngine:
    """Classify requests and describe the first reasoning steps."""

    name = "reasoning"

    _COMMAND_WORDS = {
        "ask",
        "complete",
        "decide",
        "exit",
        "help",
        "knowledge",
        "learn",
        "open",
        "close",
        "plan",
        "progress",
        "reason",
        "recommend",
        "remember",
        "run",
        "start",
        "stop",
        "turn",
        "set",
        "show",
    }
    _QUESTION_WORDS = {
        "can",
        "could",
        "did",
        "do",
        "does",
        "how",
        "is",
        "should",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
    }
    _MEMORY_PHRASES = (
        "what do you remember",
        "what have you remembered",
        "show my memories",
        "retrieve my memories",
        "save this memory",
        "store this memory",
    )
    _PLANNING_MARKERS = (
        "plan ",
        "plan:",
        "create a plan",
        "make a plan",
        "break down",
        "step-by-step",
        "to-do",
        "todo",
        "my goal",
    )
    _ENGINEERING_MARKERS = (
        "build ",
        "code ",
        "debug ",
        "develop ",
        "engineer ",
        "fix ",
        "implement ",
        "integrate ",
        "program ",
        "refactor ",
        "stabilize ",
        "test ",
        "upgrade ",
    )
    _ENGINEERING_TERMS = {
        "api",
        "application",
        "app",
        "backend",
        "bug",
        "code",
        "database",
        "dependency",
        "endpoint",
        "feature",
        "frontend",
        "function",
        "integration",
        "module",
        "python",
        "refactor",
        "repository",
        "server",
        "software",
        "test",
        "workflow",
    }
    _PROJECT_MARKERS = (
        "project",
        "dashboard",
        "website",
        "web app",
        "mobile app",
        "product",
        "portfolio",
        "personal system",
    )

    def start(self) -> None:
        """Start the engine; reserved for future lifecycle management."""
        logger.info("Reasoning Engine ready.")

    def stop(self) -> None:
        """Stop the engine; reserved for future lifecycle management."""
        logger.info("Reasoning Engine stopped.")

    def analyze(self, request: str) -> ReasoningResult:
        """Classify a request and return a structured reasoning result."""
        if not isinstance(request, str):
            raise TypeError("A request must be text.")
        cleaned_request = request.strip()
        if not cleaned_request:
            raise ValueError("A request cannot be empty.")
        category = self.classify(cleaned_request)
        result = ReasoningResult(
            request=cleaned_request,
            category=category,
            intent=self._intent_for(category),
            reasoning_steps=self._steps_for(category),
            confidence=self._confidence_for(category),
        )
        logger.info("Request classified as %s.", category.value)
        return result

    def classify(self, request: str) -> RequestType:
        """Classify text using predictable rules with no model dependency."""
        if not isinstance(request, str):
            raise TypeError("A request must be text.")
        cleaned_request = request.strip()
        if not cleaned_request:
            return RequestType.UNKNOWN

        lower_request = cleaned_request.lower()
        first_word = lower_request.split(maxsplit=1)[0].rstrip(",:")

        if (
            lower_request == "what do you remember?"
            or first_word == "remember"
            or any(phrase in lower_request for phrase in self._MEMORY_PHRASES)
        ):
            return RequestType.MEMORY

        if self._is_planning_request(lower_request):
            return RequestType.PLANNING

        if first_word in self._COMMAND_WORDS:
            return RequestType.COMMAND

        if self._is_project_request(lower_request):
            return RequestType.PROJECT_REQUEST

        if self._is_engineering_goal(lower_request):
            return RequestType.ENGINEERING_GOAL

        if lower_request.endswith("?") or first_word in self._QUESTION_WORDS:
            return RequestType.QUESTION

        return RequestType.UNKNOWN

    @staticmethod
    def _is_planning_request(request: str) -> bool:
        """Detect common planning language without requiring an LLM."""
        return request == "plan" or any(
            marker in request for marker in ReasoningEngine._PLANNING_MARKERS
        )

    @classmethod
    def _is_engineering_goal(cls, request: str) -> bool:
        """Detect technical implementation goals with multiple signals."""
        words = set(request.replace("/", " ").replace("-", " ").split())
        marker_match = any(marker in request for marker in cls._ENGINEERING_MARKERS)
        technical_match = bool(words & cls._ENGINEERING_TERMS)
        return (marker_match and technical_match) or (
            technical_match
            and any(
                verb in request.split()[:4]
                for verb in ("improve", "add", "remove", "write", "ship")
            )
        )

    @classmethod
    def _is_project_request(cls, request: str) -> bool:
        """Detect requests about creating or improving a broader project."""
        has_project_marker = any(marker in request for marker in cls._PROJECT_MARKERS)
        has_technical_term = bool(
            set(request.replace("/", " ").replace("-", " ").split())
            & cls._ENGINEERING_TERMS
        )
        has_engineering_marker = any(
            marker in request for marker in cls._ENGINEERING_MARKERS
        )
        return has_project_marker and not (has_engineering_marker and has_technical_term)

    @staticmethod
    def _intent_for(category: RequestType) -> str:
        """Describe the likely intent of a classified request."""
        intents = {
            RequestType.QUESTION: "seek_information",
            RequestType.COMMAND: "perform_action",
            RequestType.MEMORY: "store_or_retrieve_memory",
            RequestType.PLANNING: "create_ordered_plan",
            RequestType.ENGINEERING_GOAL: "deliver_engineering_work",
            RequestType.PROJECT_REQUEST: "define_or_advance_project",
            RequestType.UNKNOWN: "clarify_request",
        }
        return intents[category]

    @staticmethod
    def _steps_for(category: RequestType) -> tuple[str, ...]:
        """Return safe, high-level reasoning steps for a category."""
        steps = {
            RequestType.QUESTION: (
                "Identify the information being requested.",
                "Gather relevant context.",
                "Formulate a concise answer.",
            ),
            RequestType.COMMAND: (
                "Identify the requested action.",
                "Check available capabilities and inputs.",
                "Execute or report the action safely.",
            ),
            RequestType.MEMORY: (
                "Identify whether the request stores or retrieves memory.",
                "Use the memory store while preserving existing entries.",
                "Confirm the memory operation.",
            ),
            RequestType.PLANNING: (
                "Extract the desired goal.",
                "Break the goal into ordered tasks.",
                "Assign priorities and initial completion status.",
            ),
            RequestType.ENGINEERING_GOAL: (
                "Identify the technical outcome and affected components.",
                "Separate implementation, validation, and integration work.",
                "Prefer small, testable changes with explicit failure handling.",
            ),
            RequestType.PROJECT_REQUEST: (
                "Identify the project outcome and intended audience.",
                "Clarify scope, constraints, and success criteria.",
                "Break the work into ordered, reviewable milestones.",
            ),
            RequestType.UNKNOWN: (
                "Inspect the request for intent.",
                "Identify missing information.",
                "Ask for clarification before acting.",
            ),
        }
        return steps[category]

    @staticmethod
    def _confidence_for(category: RequestType) -> float:
        """Return a transparent confidence estimate for rule-based results."""
        confidence = {
            RequestType.QUESTION: 0.9,
            RequestType.COMMAND: 0.9,
            RequestType.MEMORY: 0.95,
            RequestType.PLANNING: 0.9,
            RequestType.ENGINEERING_GOAL: 0.94,
            RequestType.PROJECT_REQUEST: 0.88,
            RequestType.UNKNOWN: 0.2,
        }
        return confidence[category]