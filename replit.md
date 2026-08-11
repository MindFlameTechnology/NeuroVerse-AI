# NeuroVerse AI Core

NeuroVerse AI Core 0.5.1 is a modular Python terminal application for
memories, reasoning, planning, learning, and decision support.

## Run & Operate

- Click the Replit **Run** button — it starts the `NeuroVerse AI Core` workflow.
- Manual start: `python main.py`
- Run all tests: `python -m unittest discover -s tests -v`
- Syntax check: `python -m py_compile main.py core/*.py tests/*.py`
- No external Python packages are required.

## Stack

- Python 3.13
- Standard library only
- Terminal interface with JSON-backed memory and knowledge stores

## Where things live

- `main.py` — application entry point and terminal result rendering
- `core/` — modular engines and shared services
- `core/orchestrator.py` — single request entry point coordinating the engines
- `memory/memories.json` — raw memories
- `knowledge/learned_knowledge.json` — derived knowledge
- `tests/` — standard-library unit tests

## Architecture decisions

- The application starts from `main.py` and uses only Python's standard library.
- Persistent raw memories and derived knowledge are stored separately.
- Engines are registered through the shared module registry.
- The Orchestrator coordinates existing engines without changing their
  individual responsibilities or adding terminal commands.

## Product

The terminal app supports memory capture and retrieval, model prompts, request
classification, goal planning, learning summaries, and priority-based decisions.
The Reasoning Engine distinguishes questions, commands, memory operations,
planning requests, engineering goals, and broader project requests using
explainable confidence rules.

## User preferences

Keep the core modular, dependency-free, and easy to test.

## Gotchas

- The Run workflow is a console workflow because this is an interactive terminal
  application, not a web server.
- Type `exit` to end an interactive session.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
