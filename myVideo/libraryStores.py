"""Warn when an expected library store is not mounted (REQ-053).

An unmounted disk usually leaves its mount point behind, so a store counts as
missing when its folder does not exist or is empty.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional


def storeProblem(path: Path) -> Optional[str]:
    """Return why *path* looks unmounted, or None when it is available."""
    try:
        if not path.is_dir():
            return "not found"
        if next(path.iterdir(), None) is None:
            return "empty"
    except OSError as error:
        return f"not readable ({error.strerror or error})"
    return None


_warned: set[Path] = set()


def storeWarnOnce(path: Path) -> bool:
    """Return True the first time *path* is warned about in this process."""
    if path in _warned:
        return False
    _warned.add(path)
    return True


def storesMissing(stores: Iterable[tuple[str, Path]]) -> list[tuple[str, Path, str]]:
    """Return (kind, path, problem) for each store that looks unmounted."""
    missing = []
    for kind, path in stores:
        problem = storeProblem(path)
        if problem is not None:
            missing.append((kind, path, problem))
    return missing
