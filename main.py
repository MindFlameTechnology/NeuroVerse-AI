#!/usr/bin/env python3
"""Entry point for the NeuroVerse AI Core Version 0.5.1 terminal application."""

from core.ai_engine import AIEngine, create_ai_engine
from core.config import ModelSettings
from core.decision_engine import DecisionEngine
from core.logging_config import configure_logging
from core.memory_manager import MemoryManager
from core.module_registry import ModuleRegistry
from core.learning_engine import LearningEngine
from core.orchestrator import OrchestrationResult, Orchestrator
from core.planning_engine import PlanningEngine
from core.reasoning_engine import ReasoningEngine
from core.terminal_ui import Color, TerminalUI


class NeuroVerseApp:
    """Coordinate the terminal interface and core services."""

    def __init__(self) -> None:
        self.logger = configure_logging()
        self.ui = TerminalUI()
        self.memory_manager = MemoryManager()
        self.ai_engine = self._build_ai_engine()
        self.module_registry = ModuleRegistry()
        self.reasoning_engine = ReasoningEngine()
        self.planning_engine = PlanningEngine()
        self.learning_engine = LearningEngine()
        self.decision_engine = DecisionEngine()
        self.orchestrator = Orchestrator(
            reasoning_engine=self.reasoning_engine,
            planning_engine=self.planning_engine,
            decision_engine=self.decision_engine,
            learning_engine=self.learning_engine,
            memory_manager=self.memory_manager,
            ai_engine=self.ai_engine,
        )
        self.module_registry.register(self.reasoning_engine)
        self.module_registry.register(self.planning_engine)
        self.module_registry.register(self.learning_engine)
        self.module_registry.register(self.decision_engine)
        self.module_registry.register(self.orchestrator)
        self.module_registry.start_all()
        self.learning_engine.learn_from_memories(self.memory_manager.get_memories())

    def _build_ai_engine(self) -> AIEngine:
        """Build the configured reasoning service with a clear fallback."""
        settings = ModelSettings.load()
        try:
            return create_ai_engine(settings)
        except ValueError as error:
            self.logger.warning("Invalid model configuration: %s", error)
            self.ui.status(
                f"Model configuration issue: {error}. Using local model.",
                Color.YELLOW,
            )
            return create_ai_engine(ModelSettings())

    def run(self) -> None:
        """Start the interactive NeuroVerse terminal loop."""
        # Keep the original V1 startup message for backwards compatibility.
        self.ui.status("NeuroVerse AI Core V1 is online.", Color.GREEN)
        self.ui.status("NeuroVerse AI Core Version 0.2 enhancements active.", Color.GREEN)
        self.ui.status("NeuroVerse AI Core Version 0.3 reasoning and planning active.", Color.GREEN)
        self.ui.status("NeuroVerse AI Core Version 0.4 learning active.", Color.GREEN)
        self.ui.status("NeuroVerse AI Core Version 0.5 decision engine active.", Color.GREEN)
        self.ui.status("NeuroVerse AI Core Version 0.5.1 orchestration active.", Color.GREEN)
        self.ui.status(
            "Commands: remember <text>, what do you remember?, "
            "ask <question>, reason <request>, plan <goal>, complete <number>, "
            "decide, knowledge, progress, recommend, learn, help, exit",
            Color.DIM,
        )
        self.logger.info("Application started.")

        while True:
            try:
                user_input = self.ui.prompt()
            except (EOFError, KeyboardInterrupt):
                self.ui.status("NeuroVerse AI Core V1 is offline.", Color.YELLOW)
                self.logger.info("Application stopped by interrupt.")
                self.module_registry.stop_all()
                break

            if not user_input:
                continue

            if self._handle_command(user_input):
                break

    def _handle_command(self, user_input: str) -> bool:
        """Handle one command and return whether the application should exit."""
        result = self.orchestrator.process(user_input)
        if result.should_exit:
            self.ui.status("NeuroVerse AI Core V1 is offline.", Color.YELLOW)
            self.logger.info("Application stopped by user.")
            self.module_registry.stop_all()
            return True

        self._render_result(result)
        return False

    def _render_result(self, result: OrchestrationResult) -> None:
        """Render an orchestration result while keeping the legacy CLI output."""
        if result.error:
            color = Color.RED if result.action in {"invalid", "error"} else Color.YELLOW
            self.ui.status(result.error, color)
            return

        value = result.value
        if result.action == "remember":
            self.ui.status("Memory stored.", Color.GREEN)
        elif result.action == "what do you remember?":
            memories = value or []
            if not memories:
                self.ui.status("I do not have any stored memories yet.", Color.YELLOW)
                return
            self.ui.status("Stored memories:", Color.CYAN)
            for index, memory in enumerate(memories, start=1):
                print(f"  {index}. {memory}")
        elif result.action == "ask":
            self.ui.status(str(value), Color.CYAN)
        elif result.action == "reason":
            self._render_reasoning(value)
        elif result.action == "plan":
            plan, _project = value
            self.ui.status(f"Plan created for: {plan.goal}", Color.CYAN)
            for task in plan.tasks:
                print(
                    f"  {task.order}. [{task.priority.value}] "
                    f"[{task.status.value}] {task.title}"
                )
        elif result.action == "complete":
            task, project = value
            self.ui.status(f"Completed task {task.order}: {task.title}", Color.GREEN)
            if project.status == "complete":
                self.ui.status(f"Goal completed: {project.goal}", Color.GREEN)
        elif result.action == "knowledge":
            self._render_knowledge(value)
        elif result.action == "progress":
            self._render_progress(value)
        elif result.action == "recommend":
            self._render_recommendations(value)
        elif result.action == "learn":
            self.ui.status("Knowledge updated from stored memories.", Color.GREEN)
        elif result.action == "decide":
            self._render_decision(value)
        elif result.action in {"help", "?"}:
            self._show_help()
        else:
            self.ui.status("Request completed.", Color.GREEN)

    def _render_reasoning(self, reasoning: object) -> None:
        """Render a structured Reasoning Engine result."""
        self.ui.status(
            f"Category: {reasoning.category.value} | Intent: {reasoning.intent} "
            f"| Confidence: {reasoning.confidence:.2f}",
            Color.CYAN,
        )
        print("Reasoning steps:")
        for step in reasoning.reasoning_steps:
            print(f"  - {step}")

    def _render_knowledge(self, knowledge: object) -> None:
        """Render derived knowledge without exposing storage details."""
        self.ui.status("Long-term knowledge:", Color.CYAN)
        if knowledge.long_term_knowledge:
            for entry in knowledge.long_term_knowledge:
                print(f"  - {entry.text} ({entry.occurrences} occurrence(s))")
        else:
            print("  None learned yet.")

        self.ui.status("Temporary memories:", Color.CYAN)
        if knowledge.temporary_memories:
            for entry in knowledge.temporary_memories:
                print(f"  - {entry.text}")
        else:
            print("  None currently classified as temporary.")

        if knowledge.interest_summaries:
            self.ui.status("Recurring interests:", Color.CYAN)
            for interest in knowledge.interest_summaries:
                print(f"  - {interest.summary}")

    def _render_progress(self, projects: object) -> None:
        """Render persisted project progress."""
        if not projects:
            self.ui.status("No project progress has been recorded yet.", Color.YELLOW)
            return
        self.ui.status("Project progress:", Color.CYAN)
        for project in projects:
            print(
                f"  - {project.goal}: {project.completed_tasks}/"
                f"{project.total_tasks} tasks ({project.status})"
            )

    def _render_recommendations(self, recommendations: object) -> None:
        """Render recommendations derived by the Learning Engine."""
        if not recommendations:
            self.ui.status(
                "No recommendations yet. Add memories or create a plan.",
                Color.YELLOW,
            )
            return
        self.ui.status("Recommended next actions:", Color.CYAN)
        for recommendation in recommendations:
            print(f"  - {recommendation}")

    def _render_decision(self, decision: object) -> None:
        """Render the Decision Engine result."""
        if decision.action is None:
            self.ui.status(decision.reason, Color.YELLOW)
            return
        self.ui.status(
            f"Chosen action: {decision.action} "
            f"(confidence {decision.confidence_score:.2f})",
            Color.CYAN,
        )
        print(f"  Reason: {decision.reason}")

    def _show_help(self) -> None:
        """Display available commands."""
        self.ui.status("Available commands:", Color.CYAN)
        print("  remember <text>       Save a memory")
        print("  what do you remember? Display all stored memories")
        print("  ask <question>        Send a prompt to the AI engine")
        print("  reason <request>      Classify a request and show reasoning steps")
        print("  plan <goal>           Create an ordered prioritized task plan")
        print("  complete <number>     Mark a task on the active plan complete")
        print("  knowledge             Show learned knowledge and interests")
        print("  progress              Show tracked project progress")
        print("  recommend             Recommend next actions from previous work")
        print("  learn                 Relearn from stored memories")
        print("  decide                Choose the highest-priority pending task")
        print("  help                  Show this help message")
        print("  exit                  Close NeuroVerse AI Core")


def run() -> None:
    """Create and run the application."""
    NeuroVerseApp().run()


if __name__ == "__main__":
    run()