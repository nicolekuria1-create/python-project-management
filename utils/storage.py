"""JSON persistence helper functions."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from models.tracker import Tracker

LOGGER = logging.getLogger(__name__)


def load_tracker(storage_path: Path) -> Tracker:
    """Load tracker data from disk, handling missing or malformed files."""
    try:
        raw = storage_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        LOGGER.warning("Storage file missing. Starting with empty dataset: %s", storage_path)
        return Tracker()
    except OSError as error:
        LOGGER.error("Unable to read storage file: %s", error)
        return Tracker()

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        LOGGER.error("Storage file is malformed JSON. Starting with empty dataset.")
        return Tracker()

    return Tracker.from_dict(payload)


def save_tracker(tracker: Tracker, storage_path: Path) -> None:
    """Write tracker data to disk as formatted JSON."""
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    payload = tracker.to_dict()
    storage_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
