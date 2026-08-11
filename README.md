# NeuroVerse AI Core Version 0.5.1

NeuroVerse AI Core Version 0.5.1 is a small, modular terminal foundation for a
future AI operating system. It stores memories locally, provides a configurable
language model interface, classifies requests, creates prioritized plans,
learns durable knowledge, selects the next planned action, and keeps optional
future capabilities isolated from the core. Version 0.5.1 focuses on
stabilization, explainable classification, defensive error handling, and a
central request Orchestrator. It does not add new terminal commands.

## Requirements

- Python 3.10 or newer

No external Python packages are required.

## Run the application

### From the Replit Run button

Click **Run** at the top of the workspace. The Run button starts the
`NeuroVerse AI Core` workflow, which launches `python main.py` in the console.
The application is interactive, so enter commands at the `>` prompt.

From the project directory, run:

```bash
python main.py
```

To stop the terminal application, enter:

```text
exit
```

The application starts with the original V1 status message, followed by the
Version 0.2, Version 0.3, Version 0.4, Version 0.5, and Version 0.5.1 status
messages:

```text
NeuroVerse AI Core V1 is online.
NeuroVerse AI Core Version 0.2 enhancements active.
NeuroVerse AI Core Version 0.3 reasoning and planning active.
NeuroVerse AI Core Version 0.4 learning active.
NeuroVerse AI Core Version 0.5 decision engine active.
NeuroVerse AI Core Version 0.5.1 orchestration active.
```

## Commands

Save a memory:

```text
remember I enjoy learning about artificial intelligence
```

View all stored memories:

```text
what do you remember?
```

Send a prompt to the reasoning engine:

```text
ask Summarize what you know about me
```

Classify a request with the Reasoning Engine:

```text
reason Can you help me understand this?
```

The engine returns a category (`question`, `command`, `memory`, `planning`,
`engineering_goal`, `project_request`, or `unknown`), intent, confidence, and
ordered reasoning steps. Engineering goals and project requests use explicit
technical and project signals, so their confidence remains explainable without
requiring a language-model call.

Create a plan from a goal:

```text
plan build a personal knowledge dashboard
```

The Planning Engine returns ordered tasks with `high`, `medium`, or `low`
priorities. New tasks start with `pending` status and can be marked complete by
future interfaces without changing the plan format.

Show derived knowledge, temporary memories, and recurring interests:

```text
knowledge
```

Track the active plan:

```text
progress
complete 1
```

Get recommendations based on previous memories and project work:

```text
recommend
```

Refresh learned knowledge from the raw memory store:

```text
learn
```

Choose the highest-priority pending task from the active plan:

```text
decide
```

The Decision Engine ignores completed tasks, selects the highest-priority
pending task, uses task order to break priority ties, and returns the chosen
action, explanation, and confidence score. If no task is pending, it returns a
safe no-action result.

Show available commands:

```text
help
```

Exit the application:

```text
exit
```

Memories are stored in `memory/memories.json`, one JSON string per memory.
Application logs are written to `data/neuroverse.log`.

## Model configuration

Model settings live in `config/model_settings.json`:

```json
{
  "provider": "local",
  "model": "neuroverse-local-v1",
  "endpoint": "",
  "timeout_seconds": 30,
  "temperature": 0.2
}
```

The default `local` provider is dependency-free and works offline. To connect
to a compatible remote service, set `"provider"` to `"http"` and provide an
endpoint. The endpoint receives a JSON request with `model`, `prompt`,
`context`, and `temperature`, and should return `{"response": "..."}`.

The language model contract is defined in `core/ai_engine.py`, so additional
providers can be added without changing the terminal loop.

## Project structure

```text
.
├── main.py                 # Terminal loop and result rendering
├── requirements.txt        # Dependency notes
├── config/
│   └── model_settings.json # Configurable model provider settings
├── core/
│   ├── ai_engine.py        # Language model interface and providers
│   ├── config.py           # Configuration loading and validation
│   ├── decision_engine.py  # Priority-based action selection
│   ├── future_engines.py   # Interfaces for future engine families
│   ├── learning_engine.py  # Knowledge learning and project progress
│   ├── logging_config.py   # File logging setup
│   ├── memory_manager.py   # JSON memory storage class
│   ├── module_registry.py  # Engine/module registration and lifecycle
│   ├── orchestrator.py     # Central request coordination and result envelope
│   ├── planning_engine.py  # Goal decomposition and task lists
│   ├── reasoning_engine.py # Request classification and reasoning results
│   └── terminal_ui.py      # Colors, timestamps, and terminal output
├── memory/
│   └── memories.json       # Persisted memories
├── knowledge/
│   └── learned_knowledge.json # Derived knowledge, separate from raw memories
├── modules/
│   └── README.md           # Voice, document, API, and robotics boundaries
└── data/                   # Logs and future application data
```

## Engine architecture

The existing model-backed `AIEngine` remains the language-model provider
layer. The `ReasoningEngine`, `PlanningEngine`, `LearningEngine`, and
`DecisionEngine` are independent core modules registered through
`ModuleRegistry`. Version 0.5.1 adds an `Orchestrator` as the single request
entry point: it coordinates reasoning, planning, decisions, memory access,
knowledge updates, recommendations, and AI prompts while leaving each
engine's individual responsibility unchanged.

`OrchestrationResult` provides a stable, presentation-independent response with
the original request, action, reasoning metadata, value, error, and exit state.
The terminal UI renders this result, preserving all existing commands and
backward-compatible output.

The Learning Engine reads raw strings from `memory/memories.json` but writes
only derived data to `knowledge/learned_knowledge.json`. It classifies entries
as temporary or long-term using transparent rules, summarizes recurring
interests, tracks plan progress, and derives recommendations from active and
completed work.

`core/future_engines.py` defines the Learning boundary plus protocol interfaces
for future Decision, Personality, and Safety engines. The concrete Decision
Engine is implemented in `core/decision_engine.py`; Personality and Safety
remain intentionally unimplemented in Version 0.5.1.

## Tests

Run the standard-library unit test suite with:

```bash
python -m unittest discover -s tests -v
```

The test command should finish with an `OK` result. It does not modify the
project's saved memory or knowledge files because the tests use temporary
storage where persistence is needed.

The suite includes classification regression tests for questions, commands,
memory operations, planning, engineering goals, and project requests, plus
Orchestrator tests covering memory/learning coordination, plan/decision flow,
safe invalid requests, and exit handling.

For a quick syntax check, run:

```bash
python -m py_compile main.py core/*.py tests/*.py
```