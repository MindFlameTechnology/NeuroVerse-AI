"""Entry point for the NeuroVerse AI Core Version 0.3 terminal application."""

from core.ai_engine import AIEngine, create_ai_engine
from core.config import ModelSettings
from core.logging_config import configure_logging
from core.memory_manager import MemoryManager
from core.module_registry import ModuleRegistry
from core.planning_engine import Plan, PlanningEngine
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
        self.module_registry.register(self.reasoning_engine)
        self.module_registry.register(self.planning_engine)
        self.module_registry.start_all()
        self.active_plan: Plan | None = None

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
        self.ui.status(
            "Commands: remember <text>, what do you remember?, "
            "ask <question>, reason <request>, plan <goal>, help, exit",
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
        command = user_input.lower()

        if command in {"exit", "quit"}:
            self.ui.status("NeuroVerse AI Core V1 is offline.", Color.YELLOW)
            self.logger.info("Application stopped by user.")
            self.module_registry.stop_all()
            return True

        if command == "what do you remember?":
            self._show_memories()
            return False

        if command == "remember" or command.startswith("remember "):
            memory_text = user_input[len("remember") :].strip()
            if not memory_text:
                self.ui.status("Please provide text to remember.", Color.YELLOW)
            else:
                self.memory_manager.remember(memory_text)
                self.ui.status("Memory stored.", Color.GREEN)
                self.logger.info("Memory stored.")
            return False

        if command == "ask" or command.startswith("ask "):
            prompt = user_input[len("ask") :].strip()
            if not prompt:
                self.ui.status("Please provide a question after 'ask'.", Color.YELLOW)
            else:
                self._answer(prompt)
            return False

        if command == "reason" or command.startswith("reason "):
            request = user_input[len("reason") :].strip()
            if not request:
                self.ui.status("Please provide a request after 'reason'.", Color.YELLOW)
            else:
                self._show_reasoning(request)
            return False

        if command == "plan" or command.startswith("plan "):
            goal = user_input[len("plan") :].strip()
            if not goal:
                self.ui.status("Please provide a goal after 'plan'.", Color.YELLOW)
            else:
                self._show_plan(goal)
            return False

        if command in {"help", "?"}:
            self._show_help()
            return False

        self.ui.status(
            "Invalid command. Type 'help' to see available commands.", Color.RED
        )
        self.logger.warning("Invalid command received.")
        return False

    def _show_memories(self) -> None:
        """Display every stored memory."""
        memories = self.memory_manager.get_memories()
        if not memories:
            self.ui.status("I do not have any stored memories yet.", Color.YELLOW)
            return

        self.ui.status("Stored memories:", Color.CYAN)
        for index, memory in enumerate(memories, start=1):
            print(f"  {index}. {memory}")

    def _answer(self, prompt: str) -> None:
        """Send a question to the configured reasoning engine."""
        try:
            response = self.ai_engine.reason(
                prompt, self.memory_manager.get_memories()
            )
            self.ui.status(response, Color.CYAN)
        except (RuntimeError, ValueError) as error:
            self.logger.error("Reasoning request failed: %s", error)
            self.ui.status(f"Reasoning unavailable: {error}", Color.RED)

    def _show_reasoning(self, request: str) -> None:
        """Display a structured classification from the Reasoning Engine."""
        result = self.reasoning_engine.analyze(request)
        self.ui.status(
            f"Category: {result.category.value} | Intent: {result.intent} "
            f"| Confidence: {result.confidence:.2f}",
            Color.CYAN,
        )
        print("Reasoning steps:")
        for step in result.reasoning_steps:
            print(f"  - {step}")

    def _show_plan(self, goal: str) -> None:
        """Create and display an ordered plan."""
        try:
            self.active_plan = self.planning_engine.create_plan(goal)
        except ValueError as error:
            self.ui.status(str(error), Color.YELLOW)
            return

        self.ui.status(f"Plan created for: {self.active_plan.goal}", Color.CYAN)
        for task in self.active_plan.tasks:
            print(
                f"  {task.order}. [{task.priority.value}] "
                f"[{task.status.value}] {task.title}"
            )

    def _show_help(self) -> None:
        """Display available commands."""
        self.ui.status("Available commands:", Color.CYAN)
        print("  remember <text>       Save a memory")
        print("  what do you remember? Display all stored memories")
        print("  ask <question>        Send a prompt to the AI engine")
        print("  reason <request>      Classify a request and show reasoning steps")
        print("  plan <goal>           Create an ordered prioritized task plan")
        print("  help                  Show this help message")
        print("  exit                  Close NeuroVerse AI Core")


def run() -> None:
    """Create and run the application."""
    NeuroVerseApp().run()


if __name__ == "__main__":
    run()