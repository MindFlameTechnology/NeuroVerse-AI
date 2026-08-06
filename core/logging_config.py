"""Logging setup for NeuroVerse AI Core."""

import logging
from pathlib import Path


def configure_logging(log_path: Path | None = None) -> logging.Logger:
    """Configure file logging once and return the application logger."""
    target_path = log_path or Path("data/neuroverse.log")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("neuroverse")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.FileHandler(target_path, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(handler)
    return logger