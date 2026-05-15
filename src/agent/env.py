"""Load variables from a `.env` file into the process environment."""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv


def _search_roots() -> list[Path]:
    """Starting directories when walking upward for a `.env` file."""
    cwd = Path.cwd().resolve()
    package_dir = Path(__file__).resolve().parent
    roots: list[Path] = []
    for r in (cwd, package_dir):
        if r not in roots:
            roots.append(r)
    return roots


def find_dotenv_file() -> Path | None:
    """Return the first `.env` found upward from cwd or from this package, else None."""
    seen: set[Path] = set()
    for root in _search_roots():
        for d in (root, *root.parents):
            if d in seen:
                continue
            seen.add(d)
            candidate = d / ".env"
            if candidate.is_file():
                return candidate
    return None


def load_app_environment() -> Path | None:
    """Load `.env` into the environment without overriding existing variables.

    Searches from the current working directory and from the package directory,
    walking parents until a readable `.env` is found.
    """
    path = find_dotenv_file()
    if path is None:
        return None
    load_dotenv(path, override=False)
    return path
