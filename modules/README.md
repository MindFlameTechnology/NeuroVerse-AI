# Future module boundary

Optional capabilities should be added under this directory and exposed through
the `CoreModule` contract in `core/module_registry.py`.

Planned module families:

- `voice/` — speech input and output
- `documents/` — document ingestion and retrieval
- `api/` — external API adapters
- `robotics/` — device and robotics control adapters

These modules should remain optional. The Version 0.2 core must continue to
run without any of them installed or configured.