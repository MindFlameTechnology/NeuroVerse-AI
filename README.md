# NeuroVerse AI Core V1

NeuroVerse AI Core V1 is a small terminal-based foundation for a future AI
operating system. It accepts simple commands and stores memories locally in a
JSON file.

## Requirements

- Python 3.10 or newer

No external Python packages are required.

## Run the application

From the project directory, run:

```bash
python main.py
```

The application starts with:

```text
NeuroVerse AI Core V1 is online.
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

Exit the application:

```text
exit
```

Memories are stored in `memory/memories.json`, one JSON string per memory.

## Project structure

```text
.
├── main.py                 # Terminal loop and command handling
├── requirements.txt        # Dependency notes
├── core/
│   └── memory_manager.py   # JSON memory storage class
├── memory/
│   └── memories.json       # Persisted memories
└── data/                   # Reserved for future application data
```