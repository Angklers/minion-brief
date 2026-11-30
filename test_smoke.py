"""Smoke test: one Agent turn with the echo provider.

Run: .venv/bin/python test_smoke.py
Expected: the turn completes, returns text, and persists a session.
The echo provider does NOT call a real model, so this proves plumbing
(config, sessions, run state) — not tool-use quality.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENMINION_HOME", os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault(
    "OPENMINION_DATA_ROOT",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".openminion"),
)

from openminion import Agent, __version__, tool  # noqa: E402


@tool
def hello_tool(name: str = "world") -> str:
    """Return a short greeting."""
    return f"hello {name.strip() or 'world'}"


def main() -> int:
    print(f"[openminion {__version__}] smoke turn (echo provider)")
    with Agent(tools=[hello_tool], session_id="smoke-1") as agent:
        result = agent.run("Say hello in one short sentence.")
    print(f" reply: {result.text!r}")
    print(f" session: {result.session_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
