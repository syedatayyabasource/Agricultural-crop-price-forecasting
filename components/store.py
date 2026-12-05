"""Tiny JSON-file storage for accounts, listings, requests and contact messages.

This is a local/demo store. On hosts with an ephemeral disk (e.g. Streamlit
Community Cloud) these files are reset when the app restarts. Swap this module
for a real database before production use.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any, Callable

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_lock = threading.RLock()


def read(name: str, default: Any) -> Any:
    path = DATA_DIR / name
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def _write(name: str, obj: Any) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, DATA_DIR / name)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def update(name: str, default: Any, fn: Callable[[Any], Any]) -> Any:
    """Read-modify-write under a lock. `fn` mutates the object and may return a value."""
    with _lock:
        obj = read(name, default)
        result = fn(obj)
        _write(name, obj)
        return result
