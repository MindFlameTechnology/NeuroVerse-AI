# NeuroVerse AI Core Version 0.2

NeuroVerse AI Core Version 0.2 is a small, modular terminal foundation for a
future AI operating system. It stores memories locally, provides a configurable
reasoning interface, and keeps optional future capabilities isolated from the
core.

## Requirements

- Python 3.10 or newer

No external Python packages are required.

## Run the application

From the project directory, run:

```bash
python main.py
```

The application starts with the original V1 status message, followed by the
Version 0.2 status:

```text
NeuroVerse AI Core V1 is online.
NeuroVerse AI Core Version 0.2 enhancements active.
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
├── main.py                 # Terminal loop and command handling
├── requirements.txt        # Dependency notes
├── config/
│   └── model_settings.json # Configurable model provider settings
├── core/
│   ├── ai_engine.py        # Language model interface and providers
│   ├── config.py           # Configuration loading and validation
│   ├── logging_config.py   # File logging setup
│   ├── memory_manager.py   # JSON memory storage class
│   ├── module_registry.py  # Extension contract for future modules
│   └── terminal_ui.py      # Colors, timestamps, and terminal output
├── memory/
│   └── memories.json       # Persisted memories
├── modules/
│   └── README.md           # Voice, document, API, and robotics boundaries
└── data/                   # Logs and future application data
```