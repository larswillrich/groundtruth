"""Locate bundled defaults (view templates, demo programme).

Installed from a wheel they live in `groundtruth/_defaults/`; in a source
checkout they live at the repository root. Either way, callers get a path.
"""

from __future__ import annotations

from pathlib import Path

_PKG = Path(__file__).resolve().parent
_REPO = _PKG.parents[1]
_LAYOUT = {"views": ("_defaults/views", "views"), "demo": ("_defaults/demo", "demo/phoenix")}


def default_dir(name: str) -> Path:
    packaged, in_repo = _LAYOUT[name]
    for candidate in (_PKG / packaged, _REPO / in_repo):
        if candidate.is_dir():
            return candidate
    raise FileNotFoundError(f"bundled '{name}' not found")


def resolve_views(explicit: str | None) -> Path:
    """--views wins; else ./views in the current workspace; else the bundled defaults."""
    if explicit:
        return Path(explicit)
    local = Path("views")
    return local if local.is_dir() else default_dir("views")
