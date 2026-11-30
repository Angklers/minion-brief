"""Tools + agent assembly for minion-brief.

The workflow is deliberately small and repeatable:

1. ``read_notes``  — read the raw notes file (READ_ONLY).
2. ``count_entries`` — deterministic per-day counts (READ_ONLY).
3. ``write_brief`` — write the brief Markdown file (write scope, so the
   default action policy asks for confirmation in interactive runs).

With a real model the agent decides the order and the wording of the brief.
With the echo provider the turn only proves plumbing: echo never calls
tools and never calls a model.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from openminion import Agent, tool

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INSTRUCTIONS = (
    "You are a research-brief agent. "
    "Read the notes file with read_notes, get the per-day counts with "
    "count_entries, then write a short brief (max 15 lines: totals per day "
    "plus the 3 most important highlights) with write_brief, and reply with "
    "the brief text."
)

_DATE_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


def _resolve_inside_root(path: str | Path, root: Path | None = None) -> Path:
    """Resolve *path* and refuse anything outside the project root."""
    root = PROJECT_ROOT if root is None else root
    target = (root / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    if root.resolve() not in target.parents and target != root.resolve():
        raise ValueError(f"refusing path outside project root: {path}")
    return target


@tool(min_scope="READ_ONLY", idempotent=True)
def read_notes(path: str = "data/notes.md") -> str:
    """Read the raw research-notes file and return its text."""
    return _resolve_inside_root(path).read_text(encoding="utf-8")


@tool(min_scope="READ_ONLY", idempotent=True)
def count_entries(path: str = "data/notes.md") -> str:
    """Count dated (## YYYY-MM-DD) entries per day; returns a JSON object."""
    text = _resolve_inside_root(path).read_text(encoding="utf-8")
    counts: dict[str, int] = {}
    current: str | None = None
    for line in text.splitlines():
        m = _DATE_RE.match(line.strip())
        if m:
            current = m.group(1)
            counts.setdefault(current, 0)
        elif line.strip().startswith("- ") and current is not None:
            counts[current] += 1
    return json.dumps({"days": counts, "total": sum(counts.values())}, sort_keys=True)


@tool
def write_brief(content: str, path: str = "out/brief.md") -> str:
    """Write the brief Markdown to *path* and return a confirmation."""
    target = _resolve_inside_root(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"wrote {target.relative_to(PROJECT_ROOT)} ({len(content)} chars)"


def build_agent(
    session_id: str = "brief-demo-1",
    config_path: str | None = None,
    agent_id: str | None = None,
    model: str | None = None,
) -> Agent:
    """Build the brief agent (tools are module-level, paths go in the prompt).

    Pass ``agent_id`` + ``model`` to select a provider profile (e.g. the
    ``minion-brief`` ollama profile) instead of the default echo agent.
    """
    cfg = config_path or str(PROJECT_ROOT / ".openminion" / "agents.json")
    return Agent(
        instructions=INSTRUCTIONS,
        tools=[read_notes, count_entries, write_brief],
        session_id=session_id,
        config_path=cfg,
        agent_id=agent_id,
        model=model,
    )
