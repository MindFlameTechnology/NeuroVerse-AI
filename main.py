"""Entry point for the NeuroVerse AI Core V1 terminal application."""

from core.memory_manager import MemoryManager


def run() -> None:
    """Start the interactive NeuroVerse terminal loop."""
    memory_manager = MemoryManager()

    print("NeuroVerse AI Core V1 is online.")
    print("Type 'remember <text>' to save a memory.")
    print("Type 'what do you remember?' to view memories, or 'exit' to quit.")

    while True:
        try:
            user_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nNeuroVerse AI Core V1 is offline.")
            break

        if not user_input:
            continue

        command = user_input.lower()

        if command in {"exit", "quit"}:
            print("NeuroVerse AI Core V1 is offline.")
            break

        if command == "what do you remember?":
            memories = memory_manager.get_memories()
            if not memories:
                print("I do not have any stored memories yet.")
                continue

            print("Stored memories:")
            for index, memory in enumerate(memories, start=1):
                print(f"{index}. {memory}")
            continue

        if command.startswith("remember "):
            memory_text = user_input[len("remember ") :].strip()
            if not memory_text:
                print("Please provide text to remember.")
                continue

            memory_manager.remember(memory_text)
            print("Memory stored.")
            continue

        print(
            "I do not recognize that command. Use 'remember <text>' "
            "or 'what do you remember?'."
        )


if __name__ == "__main__":
    run()